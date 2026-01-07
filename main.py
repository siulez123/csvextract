import os
import tempfile
from datetime import datetime
from pathlib import Path
from typing import List, Dict

import pandas as pd
from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment

app = FastAPI(title="Access Control Data Extractor")
templates = Jinja2Templates(directory="templates")


def parse_date(date_str: str) -> datetime:
    """Parse date string with multiple format support."""
    if pd.isna(date_str) or not str(date_str).strip():
        return None
    
    date_str = str(date_str).strip()
    
    # Common date formats to try
    formats = [
        "%m/%d/%Y %H:%M",
        "%m/%d/%Y %H:%M:%S",
        "%m/%d/%Y %I:%M:%S %p",
        "%m/%d/%Y %I:%M %p",
        "%m/%d/%Y",
        "%d/%m/%Y %H:%M",
        "%d/%m/%Y %H:%M:%S",
        "%d/%m/%Y %I:%M:%S %p",
        "%d/%m/%Y %I:%M %p",
        "%d/%m/%Y",
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    
    return None


def process_csv_to_excel(csv_path: Path, output_path: Path) -> None:
    """Process CSV file and create Excel with two sheets."""
    # Read CSV
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading CSV file: {str(e)}")
    
    if df.empty:
        raise HTTPException(status_code=400, detail="CSV file is empty")
    
    # Get first column name
    first_col = df.columns[0]
    
    # Parse dates from first column
    parsed_dates = []
    valid_rows = []
    
    for idx, row in df.iterrows():
        date_val = row[first_col]
        parsed_date = parse_date(date_val)
        
        if parsed_date is not None:
            parsed_dates.append(parsed_date)
            valid_rows.append(idx)
    
    if not parsed_dates:
        raise HTTPException(
            status_code=400, 
            detail="No valid dates found in the first column. Please check the date format."
        )
    
    # Extract unique dates (date only, no time)
    unique_dates = set()
    
    for parsed_date in parsed_dates:
        date_only = parsed_date.date()
        unique_dates.add(date_only)
    
    # Sort dates
    sorted_dates = sorted(unique_dates)
    
    # Group dates by month
    monthly_data: Dict[int, List] = {}
    for date in sorted_dates:
        month = date.month
        if month not in monthly_data:
            monthly_data[month] = []
        monthly_data[month].append(date)
    
    # Create Excel workbook
    wb = Workbook()
    
    # Sheet 1: Original Data
    ws_original = wb.active
    ws_original.title = "Original Data"
    
    # Write headers
    for col_idx, col_name in enumerate(df.columns, start=1):
        cell = ws_original.cell(row=1, column=col_idx, value=col_name)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')
    
    # Write data
    for row_idx, (_, row) in enumerate(df.iterrows(), start=2):
        for col_idx, value in enumerate(row, start=1):
            ws_original.cell(row=row_idx, column=col_idx, value=value)
    
    # Auto-adjust column widths
    for column in ws_original.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws_original.column_dimensions[column_letter].width = adjusted_width
    
    # Sheet 2: Monthly Attendance
    ws_monthly = wb.create_sheet("Monthly Attendance")
    
    # Month names
    month_names = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    ]
    
    # Write headers (month names)
    for col_idx, month_name in enumerate(month_names, start=1):
        cell = ws_monthly.cell(row=1, column=col_idx, value=month_name)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')
    
    # Find maximum number of dates in any month
    max_dates = max(len(dates) for dates in monthly_data.values()) if monthly_data else 0
    
    # Write dates by month
    for row_idx in range(2, max_dates + 2):
        for month_num in range(1, 13):
            col_idx = month_num
            month_dates = monthly_data.get(month_num, [])
            
            if row_idx - 2 < len(month_dates):
                date = month_dates[row_idx - 2]
                # Format as M/D/YY (remove leading zeros)
                month = str(date.month)
                day = str(date.day)
                year = str(date.year)[-2:]
                date_str = f"{month}/{day}/{year}"
                ws_monthly.cell(row=row_idx, column=col_idx, value=date_str)
    
    # Auto-adjust column widths for monthly sheet
    for column in ws_monthly.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 20)
        ws_monthly.column_dimensions[column_letter].width = adjusted_width
    
    # Save workbook
    wb.save(output_path)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Serve the main upload page."""
    return templates.TemplateResponse("index.html", {"request": request})


def cleanup_file(file_path: Path):
    """Background task to delete file after response is sent."""
    try:
        if file_path.exists():
            file_path.unlink()
    except:
        pass


@app.post("/process")
async def process_file(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    """Process uploaded CSV file and return Excel file."""
    # Validate file type
    if not file.filename or not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")
    
    # Create temporary files
    temp_csv = None
    temp_excel = None
    
    try:
        # Create temporary CSV file
        with tempfile.NamedTemporaryFile(mode='wb', suffix='.csv', delete=False) as tmp_csv:
            temp_csv = Path(tmp_csv.name)
            content = await file.read()
            tmp_csv.write(content)
        
        # Generate output filename
        csv_filename = Path(file.filename).stem
        excel_filename = f"{csv_filename}.xlsx"
        
        # Create temporary Excel file
        with tempfile.NamedTemporaryFile(mode='wb', suffix='.xlsx', delete=False) as tmp_excel:
            temp_excel = Path(tmp_excel.name)
        
        # Process CSV to Excel
        process_csv_to_excel(temp_csv, temp_excel)
        
        # Clean up CSV immediately after processing
        if temp_csv.exists():
            try:
                temp_csv.unlink()
            except:
                pass
        
        # Schedule Excel file deletion after response is sent
        background_tasks.add_task(cleanup_file, temp_excel)
        
        # Return Excel file as download
        return FileResponse(
            path=temp_excel,
            filename=excel_filename,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")
    
    finally:
        # Ensure CSV is deleted even if there's an error
        if temp_csv and temp_csv.exists():
            try:
                temp_csv.unlink()
            except:
                pass


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)


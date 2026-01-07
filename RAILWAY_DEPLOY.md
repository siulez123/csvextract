# Guia de Deploy no Railway

## Pré-requisitos

1. Conta no [Railway](https://railway.app) (pode usar GitHub para login)
2. Repositório Git com o código do projeto (GitHub, GitLab, etc.)

## Passo a Passo

### Opção 1: Deploy via GitHub (Recomendado)

1. **Faça push do código para o GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <seu-repositorio-github>
   git push -u origin main
   ```

2. **Acesse o Railway**
   - Vá para [railway.app](https://railway.app)
   - Faça login com sua conta GitHub

3. **Crie um novo projeto**
   - Clique em "New Project"
   - Selecione "Deploy from GitHub repo"
   - Escolha o repositório do projeto

4. **Configure o deploy**
   - O Railway detectará automaticamente o `Dockerfile`
   - Não é necessário configurar nada adicional
   - O Railway automaticamente:
     - Detecta o Dockerfile
     - Faz o build da imagem Docker
     - Expõe a aplicação na porta configurada via variável `$PORT`

5. **Aguarde o deploy**
   - O Railway fará o build automaticamente
   - Você verá os logs do build em tempo real
   - Quando concluído, a aplicação estará disponível

6. **Acesse a aplicação**
   - O Railway gerará uma URL automática (ex: `seu-projeto.railway.app`)
   - Você pode personalizar o domínio nas configurações do projeto

### Opção 2: Deploy via Railway CLI

1. **Instale o Railway CLI**
   ```bash
   npm i -g @railway/cli
   ```

2. **Faça login**
   ```bash
   railway login
   ```

3. **Inicialize o projeto**
   ```bash
   railway init
   ```

4. **Faça o deploy**
   ```bash
   railway up
   ```

5. **Acesse a aplicação**
   - O Railway fornecerá a URL da aplicação

## Configurações Importantes

### Variáveis de Ambiente

O Railway automaticamente define a variável `PORT`. A aplicação já está configurada para usar essa variável.

**Não é necessário configurar nenhuma variável de ambiente adicional** para esta aplicação funcionar.**

### Domínio Personalizado (Opcional)

1. Vá em "Settings" do seu projeto no Railway
2. Clique em "Domains"
3. Adicione seu domínio personalizado (se tiver)

### Monitoramento

- O Railway fornece logs em tempo real
- Acesse "Deployments" para ver o histórico de deploys
- Use "Metrics" para monitorar uso de recursos

## Verificação Pós-Deploy

Após o deploy, teste a aplicação:

1. Acesse a URL fornecida pelo Railway
2. Você deve ver a interface "Access Control Data Extractor"
3. Faça upload de um arquivo CSV de teste
4. Verifique se o download do Excel funciona corretamente

## Troubleshooting

### Build falha
- Verifique os logs no Railway
- Certifique-se de que todos os arquivos estão no repositório
- Verifique se o `Dockerfile` está correto

### Aplicação não inicia
- Verifique se a variável `PORT` está sendo usada corretamente
- Veja os logs de runtime no Railway

### Erro 502 Bad Gateway
- A aplicação pode estar demorando para iniciar
- Aguarde alguns segundos e tente novamente
- Verifique os logs para erros de inicialização

## Estrutura de Arquivos Necessários

Certifique-se de que estes arquivos estão no repositório:

```
csvextract/
├── main.py
├── requirements.txt
├── Dockerfile
├── templates/
│   └── index.html
└── .dockerignore (opcional, mas recomendado)
```

## Custos

- O Railway oferece um plano gratuito generoso
- Para uso básico, o plano gratuito é suficiente
- Consulte [railway.app/pricing](https://railway.app/pricing) para mais detalhes


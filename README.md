# Price Comparison System

API em Django que acompanha o preço de produtos em marketplaces. Você cadastra o link do produto, uma tarefa agendada abre a página, lê o preço e guarda o histórico de cada variação.

## O que faz

- Cadastro de produtos e dos links de cada um nos marketplaces
- Coleta automática de preços na Amazon, no Mercado Livre e na Magalu
- Histórico de preços, gravado só quando o valor muda
- Cadastro de alertas com faixa de preço e canal (e-mail ou WhatsApp)
- API REST com autenticação JWT e permissões por modelo

## Como funciona

```mermaid
flowchart LR
    A[Celery Beat] --> B[Celery Worker]
    B --> C[PriceCollectorService]
    C --> D[PlatformFactory]
    D --> E[Amazon / Mercado Livre / Magalu]
    E --> F[Playwright]
    C --> G[PriceUpdaterService]
    G --> H[(Banco de dados)]
```

- **Coleta assíncrona:** até 3 páginas abertas ao mesmo tempo, para não sobrecarregar a máquina nem os sites.
- **Falha isolada:** se um link der erro, ele é registrado no log e os outros continuam.
- **Fácil de estender:** cada marketplace é uma classe que implementa a mesma interface. Para incluir um novo, basta criar a classe e registrá-la na `PlatformFactory`.
- **Navegador desacoplado:** o Playwright fica atrás de uma interface e pode ser trocado sem mexer nas plataformas.

## Estrutura

| Pasta | Responsabilidade |
|---|---|
| `products/` | Produtos, links, alertas, histórico, serviços de coleta e tarefa do Celery |
| `scrapers/` | Leitura de preços: plataformas, fábricas, interfaces e automação do navegador |
| `users/` e `authentication/` | Usuários e tokens JWT |
| `core/` | Configurações, modelo base com auditoria, permissões e utilitários |

## Tecnologias

Python 3.13 · Django 6 · Django REST Framework · Simple JWT · Celery · RabbitMQ · Playwright · Pydantic · uv · GitHub Actions

## Como rodar

Requisitos: Python 3.13, [uv](https://docs.astral.sh/uv/) e Docker (para o RabbitMQ).

```bash
git clone https://github.com/LCapistrano25/PriceComparisonSystem.git
cd PriceComparisonSystem

uv sync
uv run playwright install chromium

cp .env.config .env        # depois, troque o valor de SECRET_KEY

uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

Para a coleta de preços, suba o RabbitMQ e, em dois terminais, o worker e o agendador:

```bash
docker run -d --name rabbitmq -p 5672:5672 rabbitmq:4

uv run celery -A core worker -l info
uv run celery -A core beat -l info
```

No admin (`http://localhost:8000/admin/`), cadastre o produto e o link e crie uma tarefa periódica com `products.tasks.scrape_product`.

> No Windows, inicie o worker com `--pool=solo`.

## Endpoints

| Rota | Descrição |
|---|---|
| `/authentication/token/` | Gera o token JWT |
| `/authentication/token/refresh/` | Renova o token |
| `/users/` | Usuários |
| `/products/` | Produtos |
| `/products/platforms/` | Links dos produtos nos marketplaces |
| `/products/alerts/` | Alertas de preço |
| `/products/history/` | Histórico de preços |

Todas as rotas, exceto as de token, exigem o cabeçalho `Authorization: Bearer <token>`.

## Testes

```bash
uv run python manage.py test
```

## Próximos passos

- Envio dos alertas por e-mail e WhatsApp (hoje o alerta é cadastrado, mas ainda não é enviado)
- Coleta na Casas Bahia
- Testes automatizados da coleta de preços

# Detecção de Animais + Geração de Alertas - IoT

> Sistema IoT completo para monitoramento de fauna, detecção automática de animais, armazenamento seguro de imagens, dashboard web interativo, sistema de alertas via Telegram e observabilidade com Grafana e Prometheus.

## 📋 Índice

- [Detecção de Animais + Geração de Alertas - IoT](#detecção-de-animais--geração-de-alertas---iot)
  - [📋 Índice](#-índice)
  - [🌿 Sobre o Projeto](#-sobre-o-projeto)
    - [Acesso Web](#acesso-web)
  - [🏗️ Arquitetura do Sistema](#️-arquitetura-do-sistema)
  - [📋 Pré-requisitos](#-pré-requisitos)
    - [Para Desenvolvimento Local](#para-desenvolvimento-local)
  - [🚀 Como Executar o Projeto](#-como-executar-o-projeto)
    - [1. Clone este repositório](#1-clone-este-repositório)
    - [2. Configure as variáveis de ambiente](#2-configure-as-variáveis-de-ambiente)
    - [3. Baixe os Modelos de IA](#3-baixe-os-modelos-de-ia)
    - [4. Execute o sistema completo](#4-execute-o-sistema-completo)
    - [5. Acesse os serviços](#5-acesse-os-serviços)
    - [6. Login padrão](#6-login-padrão)
  - [📁 Estrutura de Pastas](#-estrutura-de-pastas)
  - [🌱 Seed de Dados (Desenvolvimento)](#-seed-de-dados-desenvolvimento)
    - [O que o Seed Cria](#o-que-o-seed-cria)
    - [Como Executar](#como-executar)

## 🌿 Sobre o Projeto

Este projeto foi desenvolvido para a disciplina **SSC0952 - Internet das Coisas** do ICMC-USP. Trata-se de um sistema completo de monitoramento de fauna que integra:

- **ESP32** para captura de imagens em campo
- **Raspberry Pi** com processamento de visão computacional (YOLO)
- **Backend FastAPI** para APIs e gerenciamento de dados
- **Frontend React** para visualização e análise
- **Sistema de alertas** via Telegram
- **Observabilidade** com Grafana e Prometheus

### Acesso Web

**URL Principal**: `http://andromeda.lasdpc.icmc.usp.br:5173`

## 🏗️ Arquitetura do Sistema

![Arquitetura de alto nível](docs/arquitetura.png)

O sistema é dividido em três camadas: **Devices** (captura), **Edge** (processamento, mensageria e armazenamento) e **Cloud** (visualização e análise).

| # | Etapa |
| - | ----- |
| 1 | A ESP32-CAM envia o stream de imagens para o **Image Processor** (YOLO no Raspberry Pi) |
| 2 | Cada imagem com detecção é salva no **MinIO**, e o processador guarda a referência |
| 3 | O evento de detecção é publicado no tópico MQTT `icmc/fauna/detections` |
| 4 | O **Consumer** consome o tópico de detecções |
| 5 | Os dados são persistidos no **TimescaleDB** (PostgreSQL com séries temporais) |
| 6 | O Consumer publica um evento no tópico `icmc/fauna/notifications` |
| 7 | O **Alert Consumer** consome o tópico de notificações |
| 8 | O alerta é enviado pela **API do Telegram** |
| 9 | O **Frontend** obtém as informações pelo **Backend** |
| 10 | O Backend consulta os dados no TimescaleDB |
| 11 | O Backend recupera as imagens no MinIO |

O **Grafana** se conecta ao banco e aos tópicos de mensageria para análises e métricas.

O planejamento completo e a evolução da arquitetura estão no [quadro do Miro](https://miro.com/app/board/uXjVJTZAsM0=/).

## 📋 Pré-requisitos

### Para Desenvolvimento Local

- **Docker** e **Docker Compose**
- **Python 3.11+** (para o script de seed)

## 🚀 Como Executar o Projeto

### 0. Configuração da placa 🤖

O projeto foi feito utilizando uma ESP32 Cam AI Thinker, e para o funcionamento pleno, será necessário ter uma placa semelhante com o código que está na pasta esp32 do projeto. Há também um tópico "How to run" no readme da ESP32 que ajudará a enviar o código para a placa.


### 1. Clone este repositório

```bash
git clone https://github.com/Ryrden/iot-animal-detection-alerts.git
cd iot-animal-detection-alerts
```

### 2. Configure as variáveis de ambiente

O arquivo `.env` deve estar configurado para desenvolvimento:

```env
# Broker MQTT externo (ICMC)
MQTT_BROKER=andromeda.lasdpc.icmc.usp.br

# Configurações locais do MinIO
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin123

# Banco local
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=postgres

# Telegram (opcional) — crie um bot com o @BotFather e cole o token aqui
TELEGRAM_TOKEN=seu-token-do-bot
CHAT_ID=@icmc_fauna_alertas

# Camera video source
VIDEO_SOURCE=http://consumer:8554/stream

# Modelo de detecção
DETECTION_MODEL=yolov8m.pt

CAMERA_CODE="CAM001"
CAMERA_LOCATION="Jardim ICMC"
WEATHER_TEMPERATURE="25.0"
WEATHER_CONDITION="Ensolarado"
```

Para facilitar, você pode clonar o arquivo .env.example, rodando:

```
cp .env.example .env
```


### 3. Baixe os Modelos de IA

Baixe o modelo YOLOv8 e coloque-o na pasta `raspberry_analytics/models/`.

- YOLO v8: [Link para download](https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8m.pt)

```
curl -L -o ./raspberry_analytics/models/yolov8m.pt https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8m.pt
```

### 4. Execute o sistema completo

```bash
docker compose up --build -d
```

### 5. Acesse os serviços

| Serviço      | URL Local                  | URL Produção                             |
| ------------ | -------------------------- | ---------------------------------------- |
| **Frontend** | http://localhost:5173      | http://andromeda.lasdpc.icmc.usp.br:5173 |
| **API Docs** | http://localhost:3333/docs | Interno                                  |
| **Grafana**  | http://localhost:3000      | Interno                                  |
| **MinIO**    | http://localhost:9001      | Interno                                  |

### 6. Login padrão

- **Usuário**: `admin`
- **Senha**: `admin`

## 📁 Estrutura de Pastas

```text
iot-animal-detection-alerts/
├── 📁 backend/
│   ├── 🚀 api/                    # Backend FastAPI
│   │   ├── router/               # Endpoints da API
│   │   │   ├── auth_router.py    # Autenticação
│   │   │   ├── detection_router.py # Detecções
│   │   │   ├── image_router.py   # Servir imagens
│   │   │   └── metrics_router.py # Métricas
│   │   ├── service/              # Lógica de negócio
│   │   ├── queries/              # Consultas ao banco
│   │   ├── models.py             # Modelos de dados
│   │   └── main.py               # Aplicação principal
│   └── 📡 consumer/               # Serviço consumer MQTT
│       ├── mqtt_service.py       # Processamento MQTT
│       └── models.py             # Modelos do consumer
├── 🎨 frontend/                   # Frontend React + TypeScript
│   ├── src/
│   │   ├── components/           # Componentes React
│   │   ├── pages/               # Páginas da aplicação
│   │   ├── services/            # Chamadas à API
│   │   └── lib/                 # Utilitários (imageUtils.ts)
├── 🗄️ database/                   # Scripts SQL de inicialização
│   ├── 001.sql                  # Criação de tabelas
│   ├── 002.sql                  # Tabela de usuários
│   └── 003.sql                  # Inserção de usuário admin
├── 🤖 esp32/                      # Código do ESP32 (PlatformIO)
├── 🔬 raspberry_analytics/        # Processamento YOLO
│   ├── main.py                  # Script principal
│   └── yolo_object_detection_rtsp.py
├── 🏗️ infra/                      # Configurações de infraestrutura
├── 📊 observability/              # Grafana/Prometheus
│   ├── grafana/dashboards/      # Dashboards customizados
│   └── prometheus.yml           # Configuração de métricas
├── 🐳 docker-compose.yml          # Orquestração dos serviços
└── 🌱 seed.py                     # Script de população de dados
```

## 🌱 Seed de Dados (Desenvolvimento)

> ⚠️ **Importante**: Execute o seed apenas em desenvolvimento local. Em produção, os dados vêm dos sensores IoT reais.

### O que o Seed Cria

| Tipo             | Quantidade | Exemplo                               |
| ---------------- | ---------- | ------------------------------------- |
| 👥 **Usuários**  | 2          | admin/admin, operator/operator123    |
| 🐾 **Espécies**  | 4          | jaguar, capybara, toucan, anteater    |
| 📹 **Câmeras**   | 4          | CAM001 (192.168.1.101)                |
| 🔍 **Detecções** | 6          | Últimas 12 horas, 78%-95% confiança   |
| 🖼️ **Imagens**   | 6          | Arquivos JPEG reais com visualizações |

### Como Executar

```bash
# 1. Certifique-se que o sistema está rodando
docker compose up -d

pip install -r ./requirements.txt

# 3. Executar seed
python seed.py
```

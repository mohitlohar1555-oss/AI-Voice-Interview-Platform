# AI InterviewPro

A Voice + Text AI interview practice platform built with FastAPI and browser-native speech APIs.

## Features
- Voice mode (browser speech-to-text and speech synthesis) and text mode.
- AWS, DevOps, Docker, Linux, Jenkins, Python, Java and HR practice domains.
- Configurable experience, difficulty and interview duration.
- AI question generation, answer evaluation, follow-up feedback and score out of 100.
- Demo mode works without an API key; API mode uses an OpenAI-compatible Chat Completions API.
- Docker, Docker Compose, Jenkinsfile and Terraform EC2 starter.

## Run locally
1. Install Python 3.11+.
2. Copy `.env.example` to `.env`.
3. Set `AI_MODE=api` and `AI_API_KEY=your_key`, or keep `AI_MODE=demo`.
4. Run:
   ```bash
   pip install -r requirements.txt
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
5. Open http://localhost:8000

## Docker
```bash
cp .env.example .env
docker compose up --build
```
Open http://localhost:8000.

## AI provider
`AI_BASE_URL` defaults to `https://api.openai.com/v1`; `AI_MODEL` defaults to `gpt-4o-mini`. The backend sends requests to `/chat/completions`. Keep API keys in `.env` or a secrets manager; never expose them in browser code or commit `.env`.

## Voice support
Speech recognition uses the browser Web Speech API (Chrome/Edge support is generally best). Browser/device support and language availability vary. The UI requests `en-IN`. If microphone access or recognition is unavailable, use text mode. Speech is transcribed in the browser; the transcript is sent to the backend for evaluation.

## AWS EC2 starter
Terraform provisions a basic EC2 instance and security group in the default VPC. It assumes an existing EC2 key pair. It installs Docker but does not automatically copy or deploy this project. After provisioning, SSH in, copy the project, configure `.env`, then run `docker compose up -d --build`. Restrict SSH to your IP. For production, use HTTPS via an ALB or reverse proxy and a valid certificate. Review AWS costs before applying.

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# edit key_name and allowed_ssh_cidr
terraform init
terraform plan
terraform apply
```

## Jenkins
The pipeline builds the Docker image and runs a `/health` smoke test. Optional image publishing requires a Jenkins username/password credential named `docker-registry-credentials`. Configure the registry/image naming for your environment.

## Project structure
```text
app/       FastAPI API and AI integration
static/    Responsive frontend and browser voice features
terraform/ AWS EC2 starter infrastructure
Dockerfile
docker-compose.yml
Jenkinsfile
.env.example
```

## Important limitations / production checklist
- This is a portfolio starter, not a validated hiring assessment product.
- Demo-mode scoring is heuristic and is clearly labelled; use API mode for rubric-based AI evaluation.
- Communication feedback is based on transcript text. It does not measure personality, intelligence, honesty, confidence or employability, and must not be used as the sole basis for hiring.
- Add authentication, persistent storage, rate limiting, monitoring, data retention controls and HTTPS before public multi-user deployment.
- Obtain consent before speech transcription. Do not submit sensitive personal information.

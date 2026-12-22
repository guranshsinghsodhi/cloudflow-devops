# CloudFlow – Cloud-Native Order Tracking Service
![CI](https://github.com/guranshsinghsodhi/cloudflow-devops/actions/workflows/ci.yml/badge.svg)

A containerised order tracking REST API, deployed on AWS with a fully automated CI/CD pipeline.

## Tech stack
Python (Flask) · pytest · Docker · GitHub Actions · Terraform · AWS (ECS Fargate, ALB, ECR, DynamoDB, S3, CloudFront, CloudWatch)

## API endpoints
| Method | Endpoint | Description |
|---|---|---|
| GET | /api/health | Health check for the load balancer |
| POST | /api/orders | Place an order |
| GET | /api/orders | List all orders |
| GET | /api/orders/{id} | Track one order |
| PATCH | /api/orders/{id} | Update order status (placed → packed → shipped → delivered) |

## Run locally
    cd backend
    python -m venv venv
    source venv/Scripts/activate
    pip install -r requirements.txt
    python -m pytest -v
    python app.py

## Progress
- [x] Step 1: Flask API with automated tests
- [x] Step 2: Git + GitHub
- [x] Step 3: Docker
- [x] Step 4: CI with GitHub Actions
- [x] Step 5: AWS infrastructure with Terraform
- [x] Step 6: Continuous deployment to ECS
- [ ] Step 7: Frontend on S3 + CloudFront
- [ ] Step 8: Monitoring
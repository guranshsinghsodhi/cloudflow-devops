# CloudFlow – Cloud-Native Order Tracking Service
![CI](https://github.com/guranshsinghsodhi/cloudflow-devops/actions/workflows/ci.yml/badge.svg)

A containerised order tracking REST API, deployed on AWS with a fully automated CI/CD pipeline.

## Architecture

```mermaid
flowchart LR
    user(["User browser"])

    subgraph aws["AWS · ap-south-1 (Mumbai)"]
        cf["CloudFront<br/>HTTPS + CDN"]
        s3[("S3 bucket<br/>frontend files<br/>private, OAC only")]

        subgraph vpc["VPC 10.0.0.0/16"]
            alb["Application Load Balancer<br/>health checks on /api/health"]
            subgraph aza["AZ ap-south-1a"]
                t1["ECS Fargate task 1<br/>Flask + gunicorn"]
            end
            subgraph azb["AZ ap-south-1b"]
                t2["ECS Fargate task 2<br/>Flask + gunicorn"]
            end
        end

        ddb[("DynamoDB<br/>cloudflow-orders")]
        ecr["ECR<br/>container images"]
        cw["CloudWatch<br/>logs + alarms"]
        sns["SNS<br/>email alerts"]
    end

    user -->|HTTPS| cf
    cf -->|"/*"| s3
    cf -->|"/api/*"| alb
    alb --> t1
    alb --> t2
    t1 --> ddb
    t2 --> ddb
    ecr -.->|image pull| t1
    ecr -.->|image pull| t2
    t1 -.->|logs| cw
    t2 -.->|logs| cw
    cw -.->|alarm| sns
```

- **CloudFront** serves the website from a private S3 bucket and forwards `/api/*` to the load balancer, so the frontend and API share one HTTPS address.
- **The ALB** spreads traffic across **2 ECS Fargate tasks in 2 availability zones** and only sends requests to tasks that pass the `/api/health` check.
- **Security groups:** the containers only accept traffic from the load balancer; the S3 bucket only allows reads from this CloudFront distribution.
- **DynamoDB** stores all orders, so the containers are stateless and any task can serve any request.
- **All infrastructure is defined in Terraform.**

## CI/CD pipeline

```mermaid
flowchart LR
    dev(["git push to main"]) --> test["Run pytest"]
    dev --> lint["Lint frontend<br/>HTMLHint"]
    test --> build["Build image +<br/>container smoke test"]
    lint --> build
    build --> oidc["Log in to AWS<br/>GitHub OIDC, no stored keys"]
    oidc --> push["Push image to ECR<br/>tagged with commit SHA"]
    push --> ecs["Rolling deploy<br/>to ECS Fargate"]
    ecs --> fe["Sync frontend to S3 +<br/>CloudFront invalidation"]
    fe --> smoke["Smoke test<br/>live website + API"]
```

Pull requests run the test, lint and build stages only; deployment happens only on pushes to `main`.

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
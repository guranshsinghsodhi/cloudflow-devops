variable "aws_region" {
  description = "AWS region to deploy into"
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  description = "Name used as a prefix for all resources"
  type        = string
  default     = "cloudflow"
}

variable "image_tag" {
  description = "Which image tag (commit SHA) from ECR to run"
  type        = string
}

variable "github_repo" {
  description = "GitHub repository in the OIDC subject format: owner@owner-id/repo@repo-id"
  type        = string
  default     = "guranshsinghsodhi@187953767/cloudflow-devops@1502998160"
}
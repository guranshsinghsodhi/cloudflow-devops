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
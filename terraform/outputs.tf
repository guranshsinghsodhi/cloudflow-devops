output "ecr_repository_url" {
  description = "Where Docker images are pushed"
  value       = aws_ecr_repository.api.repository_url
}

output "dynamodb_table_name" {
  description = "Name of the orders table"
  value       = aws_dynamodb_table.orders.name
}

output "vpc_id" {
  description = "ID of the CloudFlow VPC"
  value       = aws_vpc.main.id
}

output "app_url" {
  description = "Public URL of the app"
  value       = "http://${aws_lb.main.dns_name}"
}

output "github_actions_role_arn" {
  description = "Role GitHub Actions assumes via OIDC"
  value       = aws_iam_role.github_actions.arn
}

output "website_url" {
  description = "Public HTTPS address of the website"
  value       = "https://${aws_cloudfront_distribution.main.domain_name}"
}
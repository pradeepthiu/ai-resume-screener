output "api_url" {
  description = "API Gateway URL"
  value       = aws_api_gateway_stage.prod.invoke_url
}

output "website_url" {
  description = "CloudFront Website URL"
  value       = "https://${aws_cloudfront_distribution.frontend.domain_name}"
}
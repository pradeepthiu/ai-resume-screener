variable "aws_region" {
  default = "us-east-1"
}

variable "gemini_api_key" {
  description = "Gemini API Key"
  sensitive   = true
}
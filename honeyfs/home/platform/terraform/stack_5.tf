provider "aws" {
  region = "eu-central-1"
}
resource "aws_s3_bucket" "bucket_5" {
  bucket = "acme-a809a760"
}

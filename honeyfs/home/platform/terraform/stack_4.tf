provider "aws" {
  region = "eu-central-1"
}
resource "aws_s3_bucket" "bucket_4" {
  bucket = "acme-09a68a1d"
}

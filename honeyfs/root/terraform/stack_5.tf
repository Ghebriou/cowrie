provider "aws" {
  region = "eu-central-1"
}
resource "aws_s3_bucket" "bucket_5" {
  bucket = "acme-21a076f1"
}

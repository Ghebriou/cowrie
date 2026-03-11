provider "aws" {
  region = "eu-central-1"
}
resource "aws_s3_bucket" "bucket_2" {
  bucket = "acme-6c3d3526"
}

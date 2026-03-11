provider "aws" {
  region = "eu-central-1"
}
resource "aws_s3_bucket" "bucket_1" {
  bucket = "acme-5fdb63a1"
}

provider "aws" {
  region = "eu-central-1"
}
resource "aws_s3_bucket" "bucket_4" {
  bucket = "acme-b97dab38"
}

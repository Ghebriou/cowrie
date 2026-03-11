provider "aws" {
  region = "eu-central-1"
}
resource "aws_s3_bucket" "bucket_2" {
  bucket = "acme-b1842f58"
}

provider "aws" {
  region = "eu-central-1"
}
resource "aws_s3_bucket" "bucket_3" {
  bucket = "acme-10cf182c"
}

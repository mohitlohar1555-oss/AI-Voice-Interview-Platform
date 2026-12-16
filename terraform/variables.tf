variable "aws_region" { type = string default = "ap-south-1" }
variable "instance_type" { type = string default = "t3.small" }
variable "key_name" { type = string description = "Existing EC2 key pair name" }
variable "allowed_ssh_cidr" {
  type = string
  description = "Your public IPv4 CIDR, e.g. 203.0.113.10/32"
  validation { condition = can(cidrnetmask(var.allowed_ssh_cidr)) error_message = "Enter a valid CIDR." }
}

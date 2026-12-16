output "instance_public_ip" { value = aws_instance.app.public_ip }
output "security_group_id" { value = aws_security_group.app.id }
output "next_step" { value = "SSH to the instance, copy project, configure .env, then run docker compose up -d --build. Configure HTTPS before production." }

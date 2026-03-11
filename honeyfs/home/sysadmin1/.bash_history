cd /var/www/admin-ui
cat /var/www/admin-ui/config/.env
docker ps
docker images
systemctl status nginx
journalctl -u nginx -n 50
ip a
ip route
kubectl get pods -A
ansible-playbook -i /etc/ansible/inventory/prod.ini deploy.yml
helm list -A
terraform plan

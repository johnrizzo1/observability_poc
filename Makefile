.PHONY: help build push deploy-local deploy-k8s clean

help:
	@echo "Available commands:"
	@echo "  make build         - Build Docker images"
	@echo "  make push          - Push images to registry"
	@echo "  make deploy-local  - Deploy locally with docker-compose"
	@echo "  make deploy-k8s    - Deploy to Kubernetes with Helm"
	@echo "  make clean         - Clean up resources"

build:
	@echo "Building Library Service..."
	docker build -t reading-library/library:latest ./services/library
	@echo "Building WebUI Service..."
	docker build -t reading-library/webui:latest ./services/webui

push:
	@echo "Pushing images to registry..."
	@echo "Note: Update this to push to your registry"
	# docker push reading-library/library:latest
	# docker push reading-library/webui:latest

deploy-local:
	@echo "Starting local deployment..."
	docker-compose up -d
	@echo "Services starting up..."
	@echo "WebUI: http://localhost:3002"
	@echo "Library API: http://localhost:8001"
	@echo "Grafana: http://localhost:3001 (admin/admin)"
	@echo "Prometheus: http://localhost:9092"

deploy-k8s:
	@echo "Installing Helm dependencies..."
	helm dependency update ./helm/charts/reading-library
	@echo "Deploying to Kubernetes..."
	helm upgrade --install reading-library ./helm/charts/reading-library
	@echo "Application deployed! Run 'kubectl get pods' to check status"

clean:
	@echo "Cleaning up..."
	docker-compose down -v
	# helm uninstall reading-library

logs-local:
	docker-compose logs -f

status-local:
	docker-compose ps

test-search:
	@echo "Testing book search..."
	curl -s "http://localhost:3002/api/search?q=python&limit=5" | jq .
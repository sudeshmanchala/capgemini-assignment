#!/usr/bin/env bash
set -euo pipefail

DOCKERHUB_USER="${DOCKERHUB_USER:-sudeshmanchala}"
TAG="1.0"

SERVICES=(
  "auth-service"
  "user-service"
  "restaurant-service"
  "menu-service"
  "search-service"
  "cart-service"
  "coupon-service"
  "order-service"
  "payment-service"
  "delivery-service"
  "review-service"
  "notification-service"
)

echo "=== 1. Logging in to Docker Hub ($DOCKERHUB_USER) ==="
docker login -u "$DOCKERHUB_USER"

echo "=== 2. Building & Pushing 12 Microservices + Frontend ==="
for svc in "${SERVICES[@]}"; do
  image="${DOCKERHUB_USER}/qb-${svc}:${TAG}"
  echo "--> Building $image"
  docker build -t "$image" "./services/${svc}"
  docker push "$image"
done

fe_image="${DOCKERHUB_USER}/qb-frontend:${TAG}"
docker build -t "$fe_image" "./frontend"
docker push "$fe_image"

echo "=== 3. Installing NGINX Ingress Controller (if not present) ==="
if ! kubectl get namespace ingress-nginx >/dev/null 2>&1; then
  kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/cloud/deploy.yaml
  kubectl wait --namespace ingress-nginx --for=condition=ready pod --selector=app.kubernetes.io/component=controller --timeout=180s
fi

echo "=== 4. Updating Docker Hub Images in k8s manifests & Deploying ==="
find ./k8s -name "deployment.yaml" -exec sed -i "s|DOCKERHUB_USER_PLACEHOLDER|${DOCKERHUB_USER}|g" {} +

kubectl apply -f ./k8s/namespace.yaml
kubectl apply -f ./k8s/ -R

echo "=== 5. Deployment Status ==="
kubectl get pods,svc,ingress -n quickbite

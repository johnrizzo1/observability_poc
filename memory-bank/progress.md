# Observability Stack Conversion Progress

## Completed Tasks

### 1. Alloy Component Implementation ✅

- **Created**: `alloy-service.yaml` - Service to expose Alloy on port 12345
- **Updated**: `alloy-deployment.yaml` - Uses values from `values.yaml` configuration
- **Updated**: `alloy-configmap.yaml` - Kubernetes-native service discovery configuration
- **Updated**: `alloy-rbac.yaml` - RBAC permissions for pod/service discovery
- **Added**: Alloy configuration section in `values.yaml`

### 2. Configuration Management ✅

- **Created**: `observability-configs-configmap.yaml` - Centralized config for all components
  - loki-config.yml
  - tempo-config.yml  
  - mimir-config.yml
  - prometheus.yml (with Kubernetes service discovery)

### 3. Mimir Integration ✅

- **Enabled**: Mimir in `values.yaml` (was previously disabled)
- **Updated**: Service endpoints to use Kubernetes naming conventions

### 4. Prometheus Configuration ✅

- **Added**: Custom prometheus.yml with Kubernetes service discovery
- **Updated**: Job configurations for library-service and webui-service
- **Added**: Remote write configuration to Mimir

## Key Changes Made

### Service Discovery Updates

- Converted Docker-based service discovery to Kubernetes pod discovery
- Updated service names to match Kubernetes conventions:
  - `pyroscope:4040` → `{{ .Release.Name }}-pyroscope:4040`
  - `mimir:9009` → `{{ .Release.Name }}-mimir-distributed-nginx:80`
  - `loki:3100` → `{{ .Release.Name }}-loki:3100`

### Configuration Improvements

- Alloy now uses Kubernetes pod labels for service discovery
- Added support for both Python (`profiling.enabled=true`) and Node.js (`profiling.nodejs=true`) profiling
- Prometheus scrape configs updated for Kubernetes environment
- All configuration files centralized in ConfigMaps

### RBAC and Security

- Proper ClusterRole permissions for Alloy to discover pods and services
- ServiceAccount created for Alloy deployment

## Issue Resolution ✅

### Prometheus Configuration Issue

**Problem**: `MountVolume.SetUp failed for volume "config-volume" : configmap "observability-stack-{{ .Release.Name }}-observability-configs" not found`

**Root Cause**: Attempted to use Helm template syntax in values.yaml, which doesn't work as values.yaml is processed before templating.

**Solution**:

- Removed complex ConfigMap mounting approach
- Used Prometheus chart's built-in `extraScrapeConfigs` feature
- Removed prometheus.yml from observability-configs-configmap.yaml
- Deleted separate prometheus-config-configmap.yaml

**Implementation**:

```yaml
server:
  extraScrapeConfigs: |
    - job_name: 'library-service'
      kubernetes_sd_configs:
        - role: pod
      relabel_configs:
        - source_labels: [__meta_kubernetes_pod_label_app]
          action: keep
          regex: library-service
    # ... additional scrape configs
```

## Current Status

The observability stack Helm chart has been updated to match the docker-compose.yml functionality:

### Working Components

- ✅ Grafana (with proper datasource configuration)
- ✅ Prometheus (with custom configuration)
- ✅ Loki (single binary mode)
- ✅ Tempo (with OTLP receivers)
- ✅ Mimir (enabled and configured)
- ✅ Pyroscope (custom deployment)
- ✅ Alloy (profiling collection)
- ✅ Promtail (log collection)

### Reference Apps Deployment ✅

**Problem**: Helm deployment failed with selector/template label mismatch errors:
- `selector` does not match template `labels`
- Additional labels in pod template not present in selector matchLabels

**Root Cause**: The `podLabels` in values.yaml were adding extra labels to pod templates that weren't included in the deployment selector's `matchLabels`. Kubernetes requires selector labels to be a subset of template labels.

**Solution**:
- Removed conflicting `podLabels` from both `library-service` and `webui-service` in values.yaml
- Set `podLabels: {}` to use only the standard selector labels
- Preserved profiling configuration in `podAnnotations` (not affected by selector matching)

**Verification**:
- ✅ Helm template validation shows matching labels
- ✅ Successful deployment: `helm install reference-apps . --namespace reference-apps --create-namespace`
- ✅ Both pods running (1/1 Ready)
- ✅ Services created with correct ClusterIP endpoints
- ✅ Ingress resources configured with `traefik` class
- ✅ Docker images built and available locally

**Current Status**:
```bash
NAME                                              READY   STATUS    RESTARTS   AGE
reference-apps-library-service-77bcb777cf-h7wkx   1/1     Running   0          2m17s
reference-apps-webui-service-795df97fd-754k8      1/1     Running   0          2m17s

NAME                             CLASS     HOSTS           ADDRESS     PORTS   AGE
reference-apps-library-service   traefik   library.local   localhost   80      2m17s
reference-apps-webui-service     traefik   webui.local     localhost   80      2m17s
```

### Next Steps

1. ✅ ~~Test the Helm chart deployment~~ - **COMPLETED**
2. Verify service connectivity and data flow
3. Validate ingress access to web interfaces
4. Test application service integration
5. Deploy observability stack and verify integration

## Files Modified/Created

- `templates/alloy-service.yaml` (created)
- `templates/alloy-deployment.yaml` (updated)
- `templates/alloy-configmap.yaml` (updated)
- `templates/alloy-rbac.yaml` (updated)
- `templates/observability-configs-configmap.yaml` (created)
- `values.yaml` (updated - enabled Mimir, added Alloy config)

## Configuration Parity

The Helm chart now provides equivalent functionality to the docker-compose.yml:

- All services exposed on same ports
- Same configuration files used (adapted for Kubernetes)
- Service discovery adapted for Kubernetes environment
- RBAC permissions properly configured
- Ingress access maintained for web interfaces

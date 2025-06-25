{{/*
Expand the name of the chart.
*/}}
{{- define "reference-apps.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Create a default fully qualified app name.
*/}}
{{- define "reference-apps.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{/*
Create chart name and version as used by the chart label.
*/}}
{{- define "reference-apps.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "reference-apps.labels" -}}
helm.sh/chart: {{ include "reference-apps.chart" . }}
{{ include "reference-apps.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/*
Selector labels
*/}}
{{- define "reference-apps.selectorLabels" -}}
app.kubernetes.io/name: {{ include "reference-apps.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{/*
Create the name of the service account to use
*/}}
{{- define "reference-apps.serviceAccountName" -}}
{{- if .Values.serviceAccount.create }}
{{- default (include "reference-apps.fullname" .) .Values.serviceAccount.name }}
{{- else }}
{{- default "default" .Values.serviceAccount.name }}
{{- end }}
{{- end }}

{{/*
Library Service labels
*/}}
{{- define "reference-apps.libraryService.labels" -}}
{{ include "reference-apps.labels" . }}
app.kubernetes.io/component: library-service
{{- end }}

{{/*
Library Service selector labels
*/}}
{{- define "reference-apps.libraryService.selectorLabels" -}}
{{ include "reference-apps.selectorLabels" . }}
app.kubernetes.io/component: library-service
{{- end }}

{{/*
WebUI Service labels
*/}}
{{- define "reference-apps.webuiService.labels" -}}
{{ include "reference-apps.labels" . }}
app.kubernetes.io/component: webui-service
{{- end }}

{{/*
WebUI Service selector labels
*/}}
{{- define "reference-apps.webuiService.selectorLabels" -}}
{{ include "reference-apps.selectorLabels" . }}
app.kubernetes.io/component: webui-service
{{- end }}

{{/*
Image pull policy
*/}}
{{- define "reference-apps.imagePullPolicy" -}}
{{- default .Values.global.imagePullPolicy "IfNotPresent" }}
{{- end }}

{{/*
Image registry
*/}}
{{- define "reference-apps.imageRegistry" -}}
{{- if .Values.global.imageRegistry }}
{{- printf "%s/" .Values.global.imageRegistry }}
{{- end }}
{{- end }}
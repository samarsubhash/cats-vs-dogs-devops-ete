{{- define "cats-vs-dogs.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "cats-vs-dogs.fullname" -}}
{{- printf "%s-%s" .Release.Name (include "cats-vs-dogs.name" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "cats-vs-dogs.labels" -}}
app.kubernetes.io/name: {{ include "cats-vs-dogs.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end -}}

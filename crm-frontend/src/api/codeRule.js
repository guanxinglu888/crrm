import request from '@/api/request'

export function getCodeRules() {
  return request.get('/code-rules/list')
}

export function getCodeRule(businessType) {
  return request.get('/code-rules/rule/' + businessType)
}

export function updateCodeRule(businessType, data) {
  return request.put('/code-rules/rule/' + businessType, data)
}

export function initCodeRules() {
  return request.post('/code-rules/init-defaults')
}

export function resetSequence(businessType) {
  return request.post('/code-rules/reset-sequence/' + businessType)
}

export function getBusinessTypes() {
  return request.get('/code-rules/business-types')
}

export function generatePreview(businessType, format) {
  return request.get('/code-rules/generate/' + businessType, { format_str: format })
}

export function testFormat(format) {
  return request.post('/code-rules/test-format', null, { params: { format_str: format } })
}

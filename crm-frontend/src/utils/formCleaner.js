export function cleanFormData(data, intFields = [], floatFields = []) {
  const cleaned = {}
  const skipFields = ['id', 'create_time', 'update_time', 'create_by']
  for (const [key, value] of Object.entries(data)) {
    if (skipFields.includes(key)) continue
    if (value === '' || value === 'null' || value === 'undefined') {
      cleaned[key] = null
    } else if (intFields.includes(key)) {
      if (value !== null && value !== undefined) {
        const num = Number(value)
        cleaned[key] = isNaN(num) ? null : num
      } else {
        cleaned[key] = null
      }
    } else if (floatFields.includes(key)) {
      if (value !== null && value !== undefined) {
        const num = Number(value)
        cleaned[key] = isNaN(num) ? null : num
      } else {
        cleaned[key] = null
      }
    } else {
      cleaned[key] = value
    }
  }
  return cleaned
}

export function cleanSearchParams(params) {
  const cleaned = {}
  for (const [key, value] of Object.entries(params)) {
    if (value === '' || value === null || value === undefined || value === 'null' || value === 'undefined') {
      continue
    }
    cleaned[key] = value
  }
  return cleaned
}

export const fieldTypes = {
  customer: {
    int: ['is_chain', 'owner_id', 'status'],
    float: []
  },
  lead: {
    int: ['status', 'owner_id'],
    float: []
  },
  opportunity: {
    int: ['customer_id', 'probability', 'status', 'quotation_id'],
    float: ['amount']
  },
  contract: {
    int: ['customer_id', 'opportunity_id', 'quotation_id', 'status'],
    float: ['total_amount', 'paid_amount']
  },
  delivery: {
    int: ['contract_id', 'customer_id', 'status', 'accept_status'],
    float: []
  },
  followUp: {
    int: ['customer_id', 'contract_id', 'satisfaction'],
    float: []
  },
  renewal: {
    int: ['contract_id', 'customer_id', 'status'],
    float: ['renewal_amount']
  },
  costProfit: {
    int: ['contract_id', 'customer_id'],
    float: ['revenue', 'product_cost', 'labor_cost', 'other_cost', 'total_cost', 'profit', 'profit_rate']
  },
  reminder: {
    int: ['status', 'user_id'],
    float: []
  },
  product: {
    int: ['status', 'stock_quantity', 'category_id'],
    float: ['cost_price', 'sale_price', 'min_price']
  },
  quotation: {
    int: ['customer_id', 'opportunity_id', 'status'],
    float: ['total_amount', 'final_amount', 'discount_rate']
  },
  approval: {
    int: ['approver_id'],
    float: []
  }
}

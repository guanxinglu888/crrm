import request from './request'

export const getCompetitorList = (params) => {
  return request({
    url: '/competitor/list',
    method: 'get',
    params
  })
}

export const createCompetitor = (data) => {
  return request({
    url: '/competitor/',
    method: 'post',
    data
  })
}

export const updateCompetitor = (id, data) => {
  return request({
    url: '/competitor/' + id,
    method: 'put',
    data
  })
}

export const deleteCompetitor = (id) => {
  return request({
    url: '/competitor/' + id,
    method: 'delete'
  })
}

export const getOpportunityCompetitors = (opportunityId) => {
  return request({
    url: '/competitor/opportunity/' + opportunityId + '/competitors',
    method: 'get'
  })
}

export const addOpportunityCompetitor = (opportunityId, data) => {
  return request({
    url: '/competitor/opportunity/' + opportunityId + '/competitor',
    method: 'post',
    data
  })
}

export const deleteOpportunityCompetitor = (itemId) => {
  return request({
    url: '/competitor/opportunity/competitor/' + itemId,
    method: 'delete'
  })
}
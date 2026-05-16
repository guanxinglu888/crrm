import {ApiService} from './ApiService';

class CustomerService {
  static async getCustomers(params = {}) {
    return ApiService.get('/api/customer/list', {params}, true);
  }

  static async getCustomerDetail(id) {
    return ApiService.get(`/api/customer/detail/${id}`, {}, true);
  }

  static async createCustomer(data) {
    return ApiService.post('/api/customer/create', data);
  }

  static async updateCustomer(id, data) {
    return ApiService.put(`/api/customer/update/${id}`, data);
  }

  static async searchCustomers(keyword) {
    return ApiService.get('/api/customer/search', {params: {keyword}}, true);
  }
}

class LeadService {
  static async getLeads(params = {}) {
    return ApiService.get('/api/lead/list', {params}, true);
  }

  static async createLead(data) {
    return ApiService.post('/api/lead/create', data);
  }

  static async updateLeadStatus(id, status) {
    return ApiService.put(`/api/lead/update/${id}`, {status});
  }
}

class OpportunityService {
  static async getOpportunities(params = {}) {
    return ApiService.get('/api/opportunity/list', {params}, true);
  }

  static async createOpportunity(data) {
    return ApiService.post('/api/opportunity/create', data);
  }

  static async updateOpportunity(id, data) {
    return ApiService.put(`/api/opportunity/update/${id}`, data);
  }
}

class TaskService {
  static async getTasks(params = {}) {
    return ApiService.get('/api/task/list', {params}, true);
  }

  static async createTask(data) {
    return ApiService.post('/api/task/create', data);
  }

  static async updateTask(id, data) {
    return ApiService.put(`/api/task/${id}`, data);
  }

  static async completeTask(id) {
    return ApiService.put(`/api/task/${id}`, {status: 'completed'});
  }
}

class DashboardService {
  static async getStats() {
    return ApiService.get('/api/dashboard/stats', {}, true, 60 * 1000);
  }

  static async getActivities(limit = 10) {
    return ApiService.get(
      '/api/dashboard/activities',
      {params: {limit}},
      true,
      30 * 1000
    );
  }
}

class AuthService {
  static async login(username, password) {
    return ApiService.post('/api/auth/login', {username, password});
  }

  static async logout() {
    return ApiService.post('/api/auth/logout');
  }

  static async getProfile() {
    return ApiService.get('/api/user/profile', {});
  }
}

class ContractService {
  static async getContracts(params = {}) {
    return ApiService.get('/api/contract/list', {params}, true);
  }

  static async createContract(data) {
    return ApiService.post('/api/contract/create', data);
  }
}

class FollowUpService {
  static async getFollowUps(params = {}) {
    return ApiService.get('/api/follow-up/list', {params}, true);
  }

  static async createFollowUp(data) {
    return ApiService.post('/api/followup', data);
  }
}

class RenewalService {
  static async getRenewals(params = {}) {
    return ApiService.get('/api/renewal/list', {params}, true);
  }

  static async createRenewal(data) {
    return ApiService.post('/api/renewal/create', data);
  }
}

class ApprovalService {
  static async getWorkflowList(params = {}) {
    return ApiService.get('/api/approval-workflow/list', {params}, true);
  }

  static async getPendingList() {
    return ApiService.get('/api/approval-workflow/pending-list', {}, true);
  }

  static async getApprovalHistory(params = {}) {
    return ApiService.get('/api/approval-workflow/history', {params}, true);
  }

  static async getWorkflowDetail(workflowId) {
    return ApiService.get(`/api/approval-workflow/${workflowId}`, {}, true);
  }

  static async approveRequest(recordId, data = {}) {
    return ApiService.post(`/api/approval-workflow/approve/${recordId}`, data);
  }

  static async rejectRequest(recordId, data = {}) {
    return ApiService.post(`/api/approval-workflow/reject/${recordId}`, data);
  }

  static async submitApproval(data) {
    return ApiService.post('/api/approval-workflow/submit', data);
  }
}

class NotificationService {
  static async getNotificationList(params = {}) {
    return ApiService.get('/api/notification/list', {params}, true);
  }

  static async getUnreadCount() {
    return ApiService.get('/api/notification/unread-count', {}, true, 30 * 1000);
  }

  static async markAsRead(notificationId) {
    return ApiService.put(`/api/notification/read/${notificationId}`);
  }

  static async markAllAsRead() {
    return ApiService.put('/api/notification/read-all');
  }

  static async deleteNotification(notificationId) {
    return ApiService.delete(`/api/notification/${notificationId}`);
  }
}

class MessageService {
  static async sendSms(data) {
    return ApiService.post('/api/message/send-sms', data);
  }

  static async sendEmail(data) {
    return ApiService.post('/api/message/send-email', data);
  }
}

class ProductService {
  static async getProductList(params = {}) {
    return ApiService.get('/api/product/list', {params}, true);
  }

  static async getProductDetail(id) {
    return ApiService.get(`/api/product/detail/${id}`, {}, true);
  }

  static async createProduct(data) {
    return ApiService.post('/api/product/create', data);
  }
}

class QuotationService {
  static async getQuotationList(params = {}) {
    return ApiService.get('/api/quotation/list', {params}, true);
  }

  static async getQuotationDetail(id) {
    return ApiService.get(`/api/quotation/detail/${id}`, {}, true);
  }

  static async createQuotation(data) {
    return ApiService.post('/api/quotation/create', data);
  }
}

class DeliveryService {
  static async getDeliveryList(params = {}) {
    return ApiService.get('/api/delivery/list', {params}, true);
  }

  static async createDelivery(data) {
    return ApiService.post('/api/delivery/create', data);
  }

  static async updateDeliveryStatus(id, status) {
    return ApiService.put(`/api/delivery/update/${id}`, {status});
  }
}

class MobileService {
  static async getDashboard() {
    return ApiService.get('/api/mobile/dashboard', {}, true, 60 * 1000);
  }

  static async getMyCustomers(params = {}) {
    return ApiService.get('/api/mobile/my-customers', {params}, true);
  }

  static async getTodayReminders() {
    return ApiService.get('/api/mobile/today-reminders', {}, true, 30 * 1000);
  }

  static async getFollowUpCalendar(month) {
    return ApiService.get('/api/mobile/follow-up-calendar', {params: {month}}, true);
  }

  static async getMyOpportunities(params = {}) {
    return ApiService.get('/api/mobile/my-opportunities', {params}, true);
  }

  static async updateReminderStatus(reminderId, status) {
    return ApiService.post(`/api/mobile/update-reminder-status/${reminderId}?status=${status}`);
  }

  static async mobileLogin(username, password) {
    return ApiService.post('/api/mobile/login', {username, password});
  }
}

export {
  CustomerService,
  LeadService,
  OpportunityService,
  TaskService,
  DashboardService,
  AuthService,
  ContractService,
  FollowUpService,
  RenewalService,
  ApprovalService,
  NotificationService,
  MessageService,
  ProductService,
  QuotationService,
  DeliveryService,
  MobileService,
};

import client from '@/services/api/client';

export const followupApi = {
  getTimeline: async (customerId: number, params: { page?: number; size?: number }) => {
    return client.get('/mobile/followup/customer/' + customerId + '/timeline', { params });
  },

  quickAdd: async (data: {
    customer_id: number;
    type: string;
    content: string;
    attachments?: string[];
    voice_url?: string;
    next_followup_time?: string;
  }) => {
    return client.post('/mobile/followup/quick-add', data);
  },

  voiceToText: async (audioUri: string) => {
    const formData = new FormData();
    formData.append('audio', { uri: audioUri, type: 'audio/m4a', name: 'recording.m4a' } as any);
    return client.post('/mobile/followup/voice-to-text', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },

  getDetail: async (id: number) => {
    return client.get('/mobile/followup/' + id);
  },

  update: async (id: number, data: any) => {
    return client.put('/mobile/followup/' + id, data);
  },

  delete: async (id: number) => {
    return client.delete('/mobile/followup/' + id);
  },
};

export default followupApi;

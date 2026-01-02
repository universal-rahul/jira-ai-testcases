import axios, { AxiosInstance } from 'axios';
import { JIRATicket, GenerationResponse, TestCase } from '../types/testcase';

class APIClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: '/api',
      timeout: 60000,
      headers: {
        'Content-Type': 'application/json'
      }
    });
  }

  // JIRA API
  async fetchJiraTicket(
    ticketId: string, 
    email: string, 
    apiToken: string,
    fields: string[] = ['summary', 'description', 'customfield_12203']
  ): Promise<JIRATicket> {
    const response = await this.client.post('/jira/fetch', {
      ticket_id: ticketId,
      jira_email: email,
      jira_api_token: apiToken,
      fields
    });
    return response.data;
  }

  // PDF API
  async parsePDF(file: File): Promise<{ doc_id: string; meta: any }> {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await this.client.post('/pdf/parse', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    });
    return response.data;
  }

  // AI Generation API
  async generateTestCases(
    ticket: JIRATicket,
    docId: string | null,
    config: any = {}
  ): Promise<GenerationResponse> {
    const response = await this.client.post('/ai/generate', {
      ticket,
      doc_id: docId || '',  // Empty string if no document uploaded
      generation_config: {
        max_testcases: 80,
        include_non_functional: true,
        ...config
      }
    });
    return response.data;
  }

  // Excel API
  async generateExcel(testcases: TestCase[]): Promise<Blob> {
    const response = await this.client.post('/excel/generate', {
      selected_testcases: testcases,
      template_name: 'testcase_template.xlsx'
    }, {
      responseType: 'blob'
    });
    return response.data;
  }
}

export default new APIClient();

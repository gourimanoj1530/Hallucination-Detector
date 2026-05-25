import axios from 'axios';

const BASE_URL = 'http://127.0.0.1:8000';

export const api = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' }
});

export const uploadDocument = async (file: File) => {
  const formData = new FormData();
  formData.append('file', file);
  const res = await axios.post(`${BASE_URL}/api/upload/`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
  return res.data;
};

export const evaluateDocument = async (collectionName: string, documentName: string) => {
  const res = await api.post('/api/evaluate/', {
    collection_name: collectionName,
    document_name: documentName
  });
  return res.data;
};

export const getAllRuns = async () => {
  const res = await api.get('/api/evaluate/runs');
  return res.data;
};

export const getRunResults = async (runId: number) => {
  const res = await api.get(`/api/evaluate/runs/${runId}`);
  return res.data;
};

export const generateQuestions = async (collectionName: string, documentName: string) => {
  const res = await api.post('/api/evaluate/questions', {
    collection_name: collectionName,
    document_name: documentName
  });
  return res.data;
};
const API_BASE = '';

export interface ConvertResult {
  success: boolean;
  filename: string;
  download_url: string;
  warnings?: { row_number: number; message: string }[];
}

export async function uploadAndConvert(file: File): Promise<ConvertResult> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE}/api/convert`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: '转换失败' }));
    throw new Error(error.detail || '转换失败');
  }

  return response.json();
}

export function getDownloadUrl(filename: string): string {
  return `${API_BASE}/api/download/${filename}`;
}

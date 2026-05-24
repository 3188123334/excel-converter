import { useState } from 'react';
import UploadBox from './components/UploadBox';
import ConvertButton from './components/ConvertButton';
import ResultCard from './components/ResultCard';
import ErrorMessage from './components/ErrorMessage';
import { uploadAndConvert, type ConvertResult } from './api/convert';

export default function App() {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ConvertResult | null>(null);
  const [error, setError] = useState('');

  const handleConvert = async () => {
    if (!file) {
      setError('请先选择文件');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const res = await uploadAndConvert(file);
      setResult(res);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : '转换失败');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setFile(null);
    setResult(null);
    setError('');
  };

  return (
    <div className="app">
      <div className="card">
        <h1 className="title">Excel 转换工具</h1>

        {result ? (
          <ResultCard filename={result.filename} />
        ) : (
          <>
            <UploadBox onFileSelect={setFile} disabled={loading} />
            <ConvertButton onClick={handleConvert} disabled={!file || loading} loading={loading} />
          </>
        )}

        {error && <ErrorMessage message={error} onClose={() => setError('')} />}

        {result && (
          <button className="reset-button" onClick={handleReset}>
            继续转换
          </button>
        )}
      </div>
    </div>
  );
}

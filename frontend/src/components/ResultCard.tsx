import { getDownloadUrl } from '../api/convert';

interface ResultCardProps {
  filename: string;
}

export default function ResultCard({ filename }: ResultCardProps) {
  const downloadUrl = getDownloadUrl(filename);

  return (
    <div className="result-card">
      <p className="result-text">转换成功</p>
      <a
        className="download-button"
        href={downloadUrl}
        download={filename}
      >
        下载处理后文件
      </a>
    </div>
  );
}

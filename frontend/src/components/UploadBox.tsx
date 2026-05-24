import { useRef, useState } from 'react';

interface UploadBoxProps {
  onFileSelect: (file: File) => void;
  disabled: boolean;
}

export default function UploadBox({ onFileSelect, disabled }: UploadBoxProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [fileName, setFileName] = useState('');

  const handleClick = () => {
    inputRef.current?.click();
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setFileName(file.name);
      onFileSelect(file);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    const file = e.dataTransfer.files?.[0];
    if (file) {
      setFileName(file.name);
      onFileSelect(file);
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
  };

  return (
    <div
      className="upload-box"
      onClick={handleClick}
      onDrop={handleDrop}
      onDragOver={handleDragOver}
      style={{ cursor: disabled ? 'not-allowed' : 'pointer', opacity: disabled ? 0.6 : 1 }}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".xlsx,.xls"
        onChange={handleChange}
        disabled={disabled}
        style={{ display: 'none' }}
      />
      {fileName ? (
        <p className="upload-filename">{fileName}</p>
      ) : (
        <>
          <p className="upload-hint">点击或拖拽上传 Excel 文件</p>
          <p className="upload-sub">支持 .xlsx / .xls</p>
        </>
      )}
    </div>
  );
}

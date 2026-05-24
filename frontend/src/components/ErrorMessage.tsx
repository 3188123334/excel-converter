interface ErrorMessageProps {
  message: string;
  onClose: () => void;
}

export default function ErrorMessage({ message, onClose }: ErrorMessageProps) {
  return (
    <div className="error-message">
      <span>{message}</span>
      <button className="error-close" onClick={onClose}>x</button>
    </div>
  );
}

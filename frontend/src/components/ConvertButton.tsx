interface ConvertButtonProps {
  onClick: () => void;
  disabled: boolean;
  loading: boolean;
}

export default function ConvertButton({ onClick, disabled, loading }: ConvertButtonProps) {
  return (
    <button
      className="convert-button"
      onClick={onClick}
      disabled={disabled}
    >
      {loading ? '转换中...' : '开始转换'}
    </button>
  );
}

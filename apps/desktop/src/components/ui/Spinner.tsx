type SpinnerProps = {
  label?: string;
};

function Spinner({ label = "Loading..." }: SpinnerProps) {
  return (
    <span className="spinner-row">
      <span className="spinner" aria-hidden="true" />
      {label}
    </span>
  );
}

export default Spinner;

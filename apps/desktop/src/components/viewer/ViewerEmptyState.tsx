type ViewerEmptyStateProps = {
  message?: string;
};

function ViewerEmptyState({ message = "Preview not available" }: ViewerEmptyStateProps) {
  return <div className="viewer-empty-state">{message}</div>;
}

export default ViewerEmptyState;

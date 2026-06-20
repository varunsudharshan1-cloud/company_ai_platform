export function SourceList({ sources }: { sources: string[] }) {
  if (!sources.length) {
    return <p className="text-sm text-slate-400">No sources cited.</p>;
  }
  return (
    <ul className="space-y-2">
      {sources.map((source) => (
        <li key={source}>
          <a
            href={source}
            target="_blank"
            rel="noreferrer"
            className="text-sm text-indigo-300 hover:text-indigo-200"
          >
            {source}
          </a>
        </li>
      ))}
    </ul>
  );
}

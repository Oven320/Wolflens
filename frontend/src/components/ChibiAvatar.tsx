const variants = [
  ["#6b4b33", "#3aa0ff", "short"],
  ["#1f2937", "#8b5cf6", "bob"],
  ["#e8c76c", "#34c97b", "long"],
  ["#7ccf8e", "#f97393", "twin"],
  ["#2b365f", "#f5a623", "short"],
  ["#8b5cf6", "#6ec6ff", "long"],
  ["#f08aa9", "#5ee0b7", "bob"],
  ["#d97736", "#9b6dff", "messy"],
  ["#4f805d", "#4a8af4", "bob"],
  ["#c0c7d8", "#ff6b6b", "short"]
];

interface ChibiAvatarProps {
  index?: number;
  size?: number;
  active?: boolean;
  muted?: boolean;
}

export function ChibiAvatar({ index = 0, size = 76, active = false, muted = false }: ChibiAvatarProps) {
  const [hair, cloth, style] = variants[index % variants.length];
  const glow = active ? "#6D8CFF" : "#DCE6FF";
  const opacity = muted ? 0.48 : 1;

  return (
    <svg width={size} height={size} viewBox="0 0 96 96" className="drop-shadow-sm" style={{ opacity }}>
      <circle cx="48" cy="48" r="43" fill="#fff" stroke={glow} strokeWidth={active ? 5 : 2} />
      <rect x="31" y="66" width="34" height="21" rx="12" fill={cloth} />
      {style === "long" && <path d="M22 35c0-21 52-22 52 0v38c-12 9-40 9-52 0Z" fill={hair} />}
      {style === "twin" && (
        <>
          <ellipse cx="24" cy="48" rx="12" ry="21" fill={hair} />
          <ellipse cx="72" cy="48" rx="12" ry="21" fill={hair} />
        </>
      )}
      {style === "bob" && <path d="M22 39c1-24 51-24 53 0v23c-12 8-40 8-53 0Z" fill={hair} />}
      {style === "messy" && <path d="M20 42c5-31 56-29 58-2-13-9-32-15-58 2Z" fill={hair} />}
      {style === "short" && <ellipse cx="48" cy="37" rx="29" ry="27" fill={hair} />}
      <circle cx="48" cy="50" r="25" fill="#FFE8D0" stroke="#F1C59B" strokeWidth="1.4" />
      <path d="M23 39c12-25 54-22 52 7-15-11-31-14-52-7Z" fill={hair} />
      <path d="M26 43c8-9 16-13 23-15-2 7-9 13-23 15Z" fill={hair} />
      <ellipse cx="38" cy="51" rx="5" ry="7" fill="#1F2937" />
      <ellipse cx="58" cy="51" rx="5" ry="7" fill="#1F2937" />
      <circle cx="40" cy="48" r="1.8" fill="#fff" />
      <circle cx="60" cy="48" r="1.8" fill="#fff" />
      <ellipse cx="33" cy="61" rx="5" ry="3" fill="#F8B4B4" opacity=".55" />
      <ellipse cx="63" cy="61" rx="5" ry="3" fill="#F8B4B4" opacity=".55" />
      <path d="M43 64q5 5 10 0" stroke="#B7795F" strokeWidth="2" strokeLinecap="round" />
      <path d="M35 80h26" stroke="#fff" strokeWidth="3" strokeLinecap="round" opacity=".5" />
    </svg>
  );
}

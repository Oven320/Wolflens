interface WolfMascotProps {
  className?: string;
}

export function WolfMascot({ className = "h-24 w-24" }: WolfMascotProps) {
  return (
    <svg className={className} viewBox="0 0 120 120" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="wolf-fur" x1="16" y1="10" x2="104" y2="112">
          <stop stopColor="#6B7897" />
          <stop offset="1" stopColor="#38445E" />
        </linearGradient>
        <filter id="wolf-shadow" x="0" y="0" width="120" height="120" colorInterpolationFilters="sRGB">
          <feDropShadow dx="0" dy="8" stdDeviation="8" floodColor="#7D96D6" floodOpacity="0.24" />
        </filter>
      </defs>
      <g filter="url(#wolf-shadow)">
        <path d="M31 44 22 15 49 36Z" fill="#4F5D7A" stroke="#27334E" strokeWidth="3" />
        <path d="M89 44 98 15 71 36Z" fill="#4F5D7A" stroke="#27334E" strokeWidth="3" />
        <path d="M28 38 24 25 39 37Z" fill="#FFC6CB" />
        <path d="M92 38 96 25 81 37Z" fill="#FFC6CB" />
        <circle cx="60" cy="63" r="41" fill="url(#wolf-fur)" stroke="#27334E" strokeWidth="3" />
        <path d="M32 64c9 18 47 24 58 0-7 34-47 39-58 0Z" fill="#FFF2E8" />
        <ellipse cx="45" cy="60" rx="14" ry="17" fill="#FFF2E8" />
        <ellipse cx="75" cy="60" rx="14" ry="17" fill="#FFF2E8" />
        <circle cx="45" cy="56" r="6" fill="#111827" />
        <circle cx="75" cy="56" r="6" fill="#111827" />
        <circle cx="47" cy="53" r="2" fill="white" />
        <circle cx="77" cy="53" r="2" fill="white" />
        <path d="M55 67q5 6 10 0" stroke="#111827" strokeWidth="3" strokeLinecap="round" />
        <path d="M48 79q12 9 24 0" stroke="#C78376" strokeWidth="3" strokeLinecap="round" />
        <circle cx="34" cy="72" r="5" fill="#FFC6CB" opacity=".68" />
        <circle cx="86" cy="72" r="5" fill="#FFC6CB" opacity=".68" />
      </g>
      <path d="M95 91c12 1 13-14 5-16" stroke="#4F5D7A" strokeWidth="9" strokeLinecap="round" />
    </svg>
  );
}

export const KineticQuoteCard = ({
  quote = "Justice delayed is justice denied.",
  keyWord = "justice",
  attribution = "— Counsel",
}: {
  quote?: string;
  keyWord?: string;
  attribution?: string;
}) => {
  const index = quote.indexOf(keyWord);
  const highlighted = index >= 0 && keyWord.length > 0;
  const parts = highlighted
    ? [
        quote.slice(0, index),
        quote.slice(index, index + keyWord.length),
        quote.slice(index + keyWord.length),
      ]
    : [quote];

  return (
    <div
      style={{
        backgroundColor: "#0D0F12",
        width: "100%",
        height: "100%",
        minHeight: "1080px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "center",
        color: "#FFFFFF",
        fontFamily: "serif",
      }}
    >
      <div
        style={{
          fontSize: 64,
          lineHeight: 1.4,
          textAlign: "center",
          maxWidth: 1400,
        }}
      >
        {parts.map((part, i) => (
          <span
            key={i}
            style={
              i === 1 && highlighted
                ? { background: "#FACC15", color: "#0D0F12", padding: "4px 10px", borderRadius: 4 }
                : {}
            }
          >
            {part}
          </span>
        ))}
      </div>
      <div style={{ marginTop: 40, fontSize: 36, opacity: 0.85 }}>
        {attribution}
      </div>
    </div>
  );
};

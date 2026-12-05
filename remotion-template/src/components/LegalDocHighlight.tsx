export const LegalDocHighlight = ({
  sentence = "The plaintiff shall be liable for all damages incurred.",
  highlightIdx = [2, 3],
}: {
  sentence?: string;
  highlightIdx?: number[];
}) => {
  const words = sentence.split(" ");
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
        fontFamily: "serif",
        color: "#FFFFFF",
        fontSize: 32,
        lineHeight: 1.8,
      }}
    >
      <div style={{ maxWidth: 1400, textAlign: "center" }}>
        {words.map((w, i) => (
          <span key={i} style={{ marginRight: 8 }}>
            {highlightIdx.includes(i) ? (
              <span
                style={{
                  backgroundColor: "rgba(250, 204, 21, 0.4)",
                  padding: "4px 10px",
                  borderRadius: 4,
                  fontWeight: "bold",
                }}
              >
                {w}
              </span>
            ) : (
              w
            )}
          </span>
        ))}
      </div>
      <div
        style={{
          marginTop: 40,
          height: 12,
          width: 600,
          background: "linear-gradient(90deg, transparent, #FACC15, transparent)",
        }}
      />
    </div>
  );
};

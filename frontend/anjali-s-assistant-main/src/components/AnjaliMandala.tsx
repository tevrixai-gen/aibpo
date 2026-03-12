interface AnjaliMandalaProps {
  active: boolean;
  size?: number;
}

const AnjaliMandala = ({ active, size = 160 }: AnjaliMandalaProps) => {
  return (
    <div className="relative flex items-center justify-center" style={{ width: size, height: size }}>
      {/* Outer ring - crimson haze */}
      {active && (
        <div
          className="absolute rounded-full border-2 border-accent/30 animate-mandala-outer"
          style={{ width: size, height: size }}
        />
      )}

      {/* Mid ring - indigo breath */}
      {active && (
        <div
          className="absolute rounded-full border-2 border-secondary/50 animate-mandala-mid"
          style={{ width: size * 0.78, height: size * 0.78 }}
        />
      )}

      {/* Inner ring - marigold pulse */}
      {active && (
        <div
          className="absolute rounded-full border-2 border-primary animate-mandala-inner"
          style={{ width: size * 0.58, height: size * 0.58 }}
        />
      )}

      {/* Avatar center */}
      <div
        className={`relative z-10 flex items-center justify-center rounded-full bg-secondary text-foreground transition-all duration-500 ${
          active ? "shadow-[0_0_40px_hsl(45_97%_56%/0.2)]" : ""
        }`}
        style={{ width: size * 0.42, height: size * 0.42 }}
      >
        <span className="font-heading text-2xl">अ</span>
      </div>
    </div>
  );
};

export default AnjaliMandala;

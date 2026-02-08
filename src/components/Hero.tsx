"use client";

import { useEffect, useRef } from "react";
import Overlay from "@/components/Overlay";

export default function Hero() {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    // Set canvas size
    const setSize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };
    setSize();

    // --- NEBULA ORB CLASS ---
    class Orb {
      x: number;
      y: number;
      radius: number;
      dx: number;
      dy: number;
      color: string;
      canvasWidth: number;
      canvasHeight: number;

      constructor(w: number, h: number) {
        this.canvasWidth = w;
        this.canvasHeight = h;
        this.radius = Math.random() * 200 + 150; // Large soft orbs
        this.x = Math.random() * w;
        this.y = Math.random() * h;
        this.dx = (Math.random() - 0.5) * 0.5; // Slow movement
        this.dy = (Math.random() - 0.5) * 0.5;

        // Premium colors: Blue, Purple, Pink, Cyan
        const colors = [
          "rgba(59, 130, 246, 0.15)", // Blue
          "rgba(168, 85, 247, 0.15)", // Purple
          "rgba(236, 72, 153, 0.15)", // Pink
          "rgba(6, 182, 212, 0.15)"   // Cyan
        ];
        this.color = colors[Math.floor(Math.random() * colors.length)];
      }

      update() {
        this.x += this.dx;
        this.y += this.dy;

        // Bounce off edges smoothly
        if (this.x < -this.radius || this.x > this.canvasWidth + this.radius) this.dx = -this.dx;
        if (this.y < -this.radius || this.y > this.canvasHeight + this.radius) this.dy = -this.dy;
      }

      draw() {
        if (!ctx) return;
        ctx.beginPath();
        // Create radial gradient for soft glow
        const gradient = ctx.createRadialGradient(this.x, this.y, 0, this.x, this.y, this.radius);
        gradient.addColorStop(0, this.color);
        gradient.addColorStop(1, "rgba(0,0,0,0)");

        ctx.fillStyle = gradient;
        ctx.fill();
        ctx.closePath();
      }
    }

    // Initialize Orbs
    const orbs: Orb[] = [];
    const orbCount = 15; // Enough to cover screen
    for (let i = 0; i < orbCount; i++) {
      orbs.push(new Orb(canvas.width, canvas.height));
    }

    // --- ANIMATION LOOP ---
    function animate() {
      if (!ctx || !canvas) return;

      // Dark background base
      ctx.fillStyle = "#030014";
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      // Add a subtle composite blend
      ctx.globalCompositeOperation = "screen";

      orbs.forEach(orb => {
        orb.update();
        orb.draw();
      });

      // Reset composition
      ctx.globalCompositeOperation = "source-over";

      requestAnimationFrame(animate);
    }

    animate();

    const handleResize = () => {
      setSize();
      // Re-initialize orbs on resize to fit new bounds (optional, but good for large changes)
    };

    window.addEventListener("resize", handleResize);
    return () => window.removeEventListener("resize", handleResize);
  }, []);

  return (
    <div className="relative" id="home">
      <canvas
        ref={canvasRef}
        className="fixed inset-0 w-full h-full -z-10 pointer-events-none"
      />
      <div className="relative z-10">
        <Overlay scrollYProgress={0} />
      </div>
    </div>
  );
}

"use client";

import { useEffect, useState } from "react";
import { motion, useSpring, useMotionValue } from "framer-motion";

export default function CustomCursor() {
    const [visible, setVisible] = useState(false);
    const [isHovering, setIsHovering] = useState(false);
    const [cursorText, setCursorText] = useState("");

    // Instant motion values for dot (0 lag)
    const mouseX = useMotionValue(0);
    const mouseY = useMotionValue(0);

    // Smooth spring animation for ring (fluid follow)
    const smoothX = useSpring(mouseX, { stiffness: 500, damping: 28, mass: 0.5 });
    const smoothY = useSpring(mouseY, { stiffness: 500, damping: 28, mass: 0.5 });

    useEffect(() => {
        const moveCursor = (e: MouseEvent) => {
            mouseX.set(e.clientX);
            mouseY.set(e.clientY);
            setVisible(true);
        };

        const hideCursor = () => setVisible(false);

        // Detect hover on interactive elements
        const handleMouseOver = (e: MouseEvent) => {
            const target = e.target as HTMLElement;
            if (
                target.tagName === "A" ||
                target.tagName === "BUTTON" ||
                target.closest("a") ||
                target.closest("button") ||
                target.classList.contains("cursor-hover")
            ) {
                setIsHovering(true);
                const text = target.getAttribute("data-cursor-text");
                if (text) setCursorText(text);
            } else {
                setIsHovering(false);
                setCursorText("");
            }
        };

        window.addEventListener("mousemove", moveCursor);
        window.addEventListener("mouseleave", hideCursor);
        document.addEventListener("mouseover", handleMouseOver);

        return () => {
            window.removeEventListener("mousemove", moveCursor);
            window.removeEventListener("mouseleave", hideCursor);
            document.removeEventListener("mouseover", handleMouseOver);
        };
    }, []);

    return (
        <>
            {/* Main Cursor Dot - Instant Follow */}
            <motion.div
                className="custom-cursor-dot"
                style={{
                    left: mouseX,
                    top: mouseY,
                    opacity: visible ? 1 : 0,
                }}
            />

            {/* Cursor Ring - Smooth Follow */}
            <motion.div
                className={`custom-cursor-ring ${isHovering ? "hovering" : ""}`}
                style={{
                    left: smoothX,
                    top: smoothY,
                    opacity: visible ? 1 : 0,
                }}
            >
                {cursorText && (
                    <span className="cursor-text">{cursorText}</span>
                )}
            </motion.div>

            {/* Cursor Glow Effect - Smooth Follow */}
            <motion.div
                className="custom-cursor-glow"
                style={{
                    left: smoothX,
                    top: smoothY,
                    opacity: visible && isHovering ? 0.6 : 0,
                }}
            />
        </>
    );
}

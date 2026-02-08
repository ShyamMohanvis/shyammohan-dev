"use client";

import React, { useEffect, useState } from "react";
import {
    ArrowRight,
    Target,
    Crown,
    Code2,
    Terminal,
    Cpu,
    Globe,
    Database,
    Layout,
    Server,
    Smartphone
} from "lucide-react";

// --- MOCK BRANDS mapped to Tech Stack ---
const TECH_STACK = [
    { name: "React", icon: Code2 },
    { name: "Next.js", icon: Globe },
    { name: "Node.js", icon: Server },
    { name: "TypeScript", icon: Terminal },
    { name: "Tailwind", icon: Layout },
    { name: "MongoDB", icon: Database },
    { name: "AI/ML", icon: Cpu },
    { name: "Mobile", icon: Smartphone },
];

// --- SUB-COMPONENTS ---
const StatItem = ({ value, label }: { value: string; label: string }) => (
    <div className="flex flex-col items-center justify-center transition-transform hover:-translate-y-1 cursor-default group">
        <span className="text-xl font-bold text-white sm:text-2xl group-hover:text-blue-400 transition-colors">{value}</span>
        <span className="text-[10px] uppercase tracking-wider text-gray-400 font-medium sm:text-xs">{label}</span>
    </div>
);

type OverlayProps = {
    scrollYProgress?: number;
};

// --- MAIN COMPONENT ---
export default function Overlay({ scrollYProgress }: OverlayProps) {
    // Animation delay wrapper
    const [mounted, setMounted] = useState(false);
    useEffect(() => {
        setMounted(true);
    }, []);

    return (
        <div className="relative w-full h-[100dvh] flex items-center justify-center overflow-hidden font-sans">
            {/* 
        SCOPED ANIMATIONS 
      */}


            {/* Container - Centered Content */}
            <div className="relative z-10 w-full max-w-7xl px-4 sm:px-6 lg:px-8">
                <div className="grid grid-cols-1 gap-8 lg:grid-cols-12 lg:gap-12 items-center">

                    {/* --- LEFT COLUMN --- */}
                    <div className="lg:col-span-7 flex flex-col justify-center space-y-6">

                        {/* Badge */}
                        <div className={`transition-opacity duration-700 ${mounted ? 'opacity-100' : 'opacity-0'} delay-100`}>
                            <div className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-3 py-1.5 backdrop-blur-md transition-colors hover:bg-white/10 glass-panel">
                                <span className="relative flex h-2 w-2">
                                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                                    <span className="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
                                </span>
                                <span className="text-[10px] sm:text-xs font-semibold uppercase tracking-wider text-blue-200 flex items-center gap-2">
                                    Open to Work
                                </span>
                            </div>
                        </div>

                        {/* Heading */}
                        <div className={`transition-all duration-700 ${mounted ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-10'} delay-200`}>
                            <h1
                                className="text-5xl sm:text-6xl lg:text-7xl xl:text-8xl font-bold tracking-tighter leading-[1.1] text-white"
                            >
                                Shyam<br />
                                <span className="bg-gradient-to-r from-blue-400 via-purple-400 to-pink-400 bg-clip-text text-transparent">
                                    Mohan
                                </span>
                            </h1>
                            <p className="text-xl sm:text-2xl text-gray-400 mt-2 font-light">
                                Full Stack Developer & AI Enthusiast
                            </p>
                        </div>

                        {/* Description */}
                        <p className={`max-w-xl text-lg text-gray-400 leading-relaxed transition-all duration-700 ${mounted ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-10'} delay-300`}>
                            Crafting scalable digital experiences that matter. Passionate about solving complex problems with modern tech.
                        </p>

                        {/* CTA Buttons */}
                        <div className={`flex flex-wrap gap-4 transition-all duration-700 ${mounted ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-10'} delay-400`}>
                            <a href="#projects" className="group inline-flex items-center justify-center gap-2 rounded-full bg-white px-8 py-3 text-sm font-bold text-zinc-950 transition-all hover:scale-[1.05] hover:bg-blue-50 hover:shadow-lg hover:shadow-blue-500/20 active:scale-[0.98]">
                                View Portfolio
                                <ArrowRight className="w-4 h-4 transition-transform group-hover:translate-x-1" />
                            </a>

                            <a href="#contact" className="group inline-flex items-center justify-center gap-2 rounded-full glass-button px-8 py-3 text-sm font-bold text-white transition-all hover:bg-white/10 hover:border-white/30">
                                Contact Me
                            </a>
                        </div>
                    </div>

                    {/* --- RIGHT COLUMN --- */}
                    <div className={`lg:col-span-5 space-y-6 lg:mt-0 transition-all duration-1000 ${mounted ? 'opacity-100 translate-x-0' : 'opacity-0 translate-x-20'} delay-500`}>

                        {/* Stats Card */}
                        <div className="relative overflow-hidden rounded-3xl border border-white/10 bg-white/5 p-8 backdrop-blur-xl shadow-2xl glass-card">
                            {/* Card Glow Effect */}
                            <div className="absolute top-0 right-0 -mr-16 -mt-16 h-64 w-64 rounded-full bg-blue-500/10 blur-3xl pointer-events-none" />

                            <div className="relative z-10">
                                <div className="flex items-center gap-4 mb-8">
                                    <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-white/10 ring-1 ring-white/20 glass-button">
                                        <Target className="h-6 w-6 text-blue-400" />
                                    </div>
                                    <div>
                                        <div className="text-3xl font-bold tracking-tight text-white">300+</div>
                                        <div className="text-sm text-gray-400">LeetCode Problems</div>
                                    </div>
                                </div>

                                {/* Progress Bar Section */}
                                <div className="space-y-3 mb-8">
                                    <div className="flex justify-between text-sm">
                                        <span className="text-gray-400">AI Hackathon</span>
                                        <span className="text-white font-medium">Winner</span>
                                    </div>
                                    <div className="h-2 w-full overflow-hidden rounded-full bg-gray-800/50">
                                        <div className="h-full w-[95%] rounded-full bg-gradient-to-r from-blue-500 to-purple-500" />
                                    </div>
                                </div>

                                <div className="h-px w-full bg-white/10 mb-6" />

                                {/* Mini Stats Grid */}
                                <div className="grid grid-cols-3 gap-4 text-center">
                                    <StatItem value="4+" label="Live Apps" />
                                    <div className="w-px h-full bg-white/10 mx-auto" />
                                    <StatItem value="7" label="Certs" />
                                    <div className="w-px h-full bg-white/10 mx-auto" />
                                    <StatItem value="100%" label="Commitment" />
                                </div>

                                {/* Tag Pills */}
                                <div className="mt-8 flex flex-wrap gap-2">
                                    <div className="inline-flex items-center gap-1.5 rounded-full border border-white/10 bg-white/5 px-3 py-1 text-[10px] font-medium tracking-wide text-blue-200 glass-button">
                                        <Crown className="w-3 h-3 text-yellow-500" />
                                        AI HACKATHON WINNER
                                    </div>
                                </div>
                            </div>
                        </div>

                        {/* Marquee Card */}
                        <div className="relative overflow-hidden rounded-3xl border border-white/10 bg-white/5 py-6 backdrop-blur-xl glass-panel">
                            <h3 className="mb-4 px-6 text-xs font-medium text-gray-400 uppercase tracking-widest text-center">My Tech Stack</h3>

                            <div
                                className="relative flex overflow-hidden"
                                style={{
                                    maskImage: "linear-gradient(to right, transparent, black 20%, black 80%, transparent)",
                                    WebkitMaskImage: "linear-gradient(to right, transparent, black 20%, black 80%, transparent)"
                                }}
                            >
                                <div className="animate-marquee flex gap-8 whitespace-nowrap px-4">
                                    {/* Triple list for seamless loop */}
                                    {[...TECH_STACK, ...TECH_STACK, ...TECH_STACK].map((tech, i) => (
                                        <div
                                            key={i}
                                            className="flex items-center gap-2 opacity-60 transition-all hover:opacity-100 hover:scale-105 cursor-default hover:text-blue-300"
                                        >
                                            {/* Icon */}
                                            <tech.icon className="h-5 w-5 fill-current" />
                                            {/* Name */}
                                            <span className="text-sm font-bold tracking-tight">
                                                {tech.name}
                                            </span>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        </div>

                    </div>
                </div>
            </div>
        </div>
    );
}

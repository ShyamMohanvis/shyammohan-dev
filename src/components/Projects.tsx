"use client";

import { motion, AnimatePresence } from "framer-motion";
import { useState } from "react";
import { ExternalLink, Github, X, Zap } from "lucide-react";

// Helper for GitHub Pages Base Path
const BASE_PATH = process.env.NODE_ENV === "production" ? "/personal_portfolio" : "";

// Project Data - Restored Original Structure
const projects = [
    {
        id: "civic-lens-ai",
        title: "CIVIC LENS AI",
        category: "🏆 HACKATHON WINNER • AI for Social Good",
        description: "🥈 2nd Runner-Up at Global AI Summit Hackathon | AI-driven civic tech platform",
        longDescription: "Ranked Top 3 among 1000+ teams at the Global AI Summit Hackathon (Jan 2026). Built a comprehensive civic-tech platform featuring AI image classification, smart routing, and SOS emergency complaints.",
        techStack: ["React", "Node.js", "Express.js", "MongoDB", "AI/ML", "Firebase"],
        repo: "https://github.com/ShyamMohanvis/CIVIC-LENS-AI",
        demo: "#",
        color: "from-yellow-600/30 to-orange-500/30",
        hoverColor: "group-hover:from-yellow-600/50 group-hover:to-orange-500/50",
        span: "md:col-span-2 md:row-span-1",
        mediaType: "image",
        badge: "🏆 HACKATHON WINNER",
        mediaUrl: `${BASE_PATH}/civic-lens-hero.png`,
        demoUrl: `${BASE_PATH}/civic-lens-hero.png`
    },
    {
        id: "namastestay",
        title: "NamasteStay",
        category: "Full Stack • Hotel Platform",
        description: "Full-stack hotel listing platform with authentication & CRUD operations",
        longDescription: "Built a complete hotel listing platform following MVC architecture with secure user authentication, CRUD operations, and image upload via Cloudinary.",
        techStack: ["Node.js", "Express.js", "MongoDB", "EJS", "Cloudinary"],
        repo: "https://github.com/ShyamMohanvis/NamasteStay",
        demo: "#",
        color: "from-purple-600/20 to-pink-500/20",
        hoverColor: "group-hover:from-purple-600/40 group-hover:to-pink-500/40",
        span: "md:col-span-1 md:row-span-1",
        mediaType: "image",
        badge: "⭐ LIVE PROJECT",
        mediaUrl: "https://images.pexels.com/photos/338504/pexels-photo-338504.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1",
        demoUrl: "https://images.pexels.com/photos/271639/pexels-photo-271639.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1"
    },
    {
        id: "resume-builder",
        title: "Resume Builder",
        category: "AI-Powered • Firebase",
        description: "AI-powered resume builder with smart content suggestions using Gemini API",
        longDescription: "Intelligent resume builder featuring Firebase authentication and AI-powered content suggestions via Gemini API with PDF export functionality.",
        techStack: ["React", "Firebase", "Gemini API", "PDF Generation", "Tailwind CSS"],
        repo: "https://github.com/ShyamMohanvis/Resume_builder",
        demo: "#",
        color: "from-green-600/20 to-teal-500/20",
        hoverColor: "group-hover:from-green-600/40 group-hover:to-teal-500/40",
        span: "md:col-span-1 md:row-span-1",
        mediaType: "image",
        badge: "🤖 AI-POWERED",
        mediaUrl: "https://images.pexels.com/photos/590016/pexels-photo-590016.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1",
        demoUrl: "https://images.pexels.com/photos/1181244/pexels-photo-1181244.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1"
    },
    {
        id: "bus-tracking",
        title: "DigiMARG (SIH 2025)",
        category: "🚀 SIH 2025 • Smart Transportation",
        description: "Real-time bus tracking & management system built for SIH 2025",
        longDescription: "DigiMARG features live GPS tracking, AI-powered ETA predictions, and centralized fleet management dashboard.",
        techStack: ["React", "Firebase", "Leaflet.js", "AI/ML", "IoT"],
        repo: "https://github.com/ShyamMohanvis/Bus-Tracking",
        demo: "#",
        color: "from-blue-600/20 to-cyan-500/20",
        hoverColor: "group-hover:from-blue-600/40 group-hover:to-cyan-500/40",
        span: "md:col-span-1 md:row-span-1",
        mediaType: "image",
        badge: "🚀 SIH 2025 PROJECT",
        mediaUrl: "https://images.pexels.com/photos/346885/pexels-photo-346885.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1",
        demoUrl: "https://images.pexels.com/photos/1252500/pexels-photo-1252500.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1"
    },
    {
        id: "portfolio-website",
        title: "Portfolio Website",
        category: "Modern Web Design • Full Stack",
        description: "Cinematic scrollytelling portfolio with stunning animations",
        longDescription: "Modern portfolio featuring cinematic scrollytelling, liquid glass aesthetics, and smooth Framer Motion animations.",
        techStack: ["Next.js", "React", "TypeScript", "Framer Motion", "Tailwind CSS"],
        repo: "https://github.com/ShyamMohanvis/Portfolio",
        demo: "#",
        color: "from-blue-600/20 to-cyan-500/20",
        hoverColor: "group-hover:from-blue-600/40 group-hover:to-cyan-500/40",
        span: "md:col-span-1 md:row-span-1",
        mediaType: "image",
        badge: "🎨 MODERN DESIGN",
        mediaUrl: "https://images.pexels.com/photos/196644/pexels-photo-196644.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1",
        demoUrl: "https://images.pexels.com/photos/577585/pexels-photo-577585.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1"
    }
];

const INITIAL_VISIBLE_COUNT = 5;

export default function Projects() {
    const [selectedId, setSelectedId] = useState<string | null>(null);
    const [visibleCount, setVisibleCount] = useState(INITIAL_VISIBLE_COUNT);

    const selectedProject = projects.find((p) => p.id === selectedId);

    return (
        <section id="projects" className="py-24 px-4 md:px-12 lg:px-24">
            <div className="max-w-7xl mx-auto">
                {/* Header */}
                <motion.div
                    className="text-center mb-16"
                    initial={{ opacity: 0, y: 20 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    viewport={{ once: true }}
                >
                    <h2 className="text-4xl md:text-6xl font-bold mb-4 bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
                        Featured Projects
                    </h2>
                    <p className="text-xl text-gray-400">Building impactful solutions with cutting-edge tech</p>
                </motion.div>

                {/* Grid - Restored to 3 columns */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 auto-rows-[250px]">
                    {projects.slice(0, visibleCount).map((project, index) => (
                        <ProjectCard
                            key={project.id}
                            project={project}
                            index={index}
                            onClick={() => setSelectedId(project.id)}
                        />
                    ))}
                </div>

                {/* Show More */}
                {visibleCount < projects.length && (
                    <div className="text-center mt-12">
                        <button
                            onClick={() => setVisibleCount((prev) => Math.min(prev + 3, projects.length))}
                            className="px-8 py-3 glass-button rounded-full text-white font-medium hover:bg-white/10 transition-all"
                        >
                            Show More Projects
                        </button>
                    </div>
                )}
            </div>

            {/* Modal */}
            <AnimatePresence>
                {selectedProject && (
                    <>
                        <motion.div
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            exit={{ opacity: 0 }}
                            onClick={() => setSelectedId(null)}
                            className="fixed inset-0 bg-black/90 backdrop-blur-xl z-50 cursor-pointer"
                        />
                        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 md:p-8 pointer-events-none">
                            <motion.div
                                layoutId={selectedProject.id}
                                className="w-full max-w-5xl max-h-[90vh] glass-panel rounded-3xl overflow-hidden flex flex-col pointer-events-auto shadow-2xl"
                            >
                                <div className="relative h-64 md:h-80 shrink-0">
                                    <img
                                        src={selectedProject.mediaUrl}
                                        alt={selectedProject.title}
                                        className="w-full h-full object-cover"
                                    />
                                    <div className="absolute inset-0 bg-gradient-to-t from-[#0a0a0a] to-transparent opacity-90" />

                                    <button
                                        onClick={() => setSelectedId(null)}
                                        className="absolute top-4 right-4 p-2 rounded-full bg-black/50 hover:bg-white/20 text-white transition-colors"
                                    >
                                        <X size={24} />
                                    </button>

                                    <div className="absolute bottom-6 left-6 md:left-8">
                                        {selectedProject.badge && (
                                            <span className="px-3 py-1 rounded-full bg-blue-500/20 text-blue-300 border border-blue-500/30 text-xs font-bold mb-3 inline-block">
                                                {selectedProject.badge}
                                            </span>
                                        )}
                                        <h2 className="text-3xl md:text-5xl font-bold text-white">{selectedProject.title}</h2>
                                    </div>
                                </div>

                                <div className="p-6 md:p-8 overflow-y-auto">
                                    <div className="grid md:grid-cols-3 gap-8">
                                        <div className="md:col-span-2 space-y-6">
                                            <div>
                                                <h3 className="text-lg font-semibold text-white mb-2 flex items-center gap-2">
                                                    <Zap className="text-yellow-400" size={20} /> About
                                                </h3>
                                                <p className="text-gray-300 leading-relaxed text-lg">{selectedProject.longDescription}</p>
                                            </div>

                                            <div className="flex gap-4 pt-4">
                                                {selectedProject.demo !== "#" && (
                                                    <a href={selectedProject.demo} target="_blank" rel="noopener noreferrer" className="px-6 py-3 bg-blue-600 hover:bg-blue-500 text-white rounded-xl font-semibold flex items-center gap-2 transition-all">
                                                        <ExternalLink size={18} /> Live Demo
                                                    </a>
                                                )}
                                                <a href={selectedProject.repo} target="_blank" rel="noopener noreferrer" className="px-6 py-3 glass-button text-white rounded-xl font-semibold flex items-center gap-2 hover:bg-white/10 transition-all">
                                                    <Github size={18} /> View Code
                                                </a>
                                            </div>
                                        </div>

                                        <div className="space-y-6">
                                            <div>
                                                <h3 className="text-lg font-semibold text-white mb-3">Tech Stack</h3>
                                                <div className="flex flex-wrap gap-2">
                                                    {selectedProject.techStack.map(tech => (
                                                        <span key={tech} className="px-3 py-1.5 rounded-lg bg-white/5 border border-white/10 text-sm text-gray-300">
                                                            {tech}
                                                        </span>
                                                    ))}
                                                </div>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            </motion.div>
                        </div>
                    </>
                )}
            </AnimatePresence>
        </section>
    );
}

function ProjectCard({ project, index, onClick }: { project: any; index: number; onClick: () => void }) {
    return (
        <motion.div
            layoutId={project.id}
            onClick={onClick}
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className={`group relative glass-card rounded-2xl overflow-hidden cursor-pointer ${project.span || 'col-span-1'} border border-white/5 hover:border-white/20`}
        >
            <div className="absolute inset-0">
                <img
                    src={project.mediaUrl}
                    alt={project.title}
                    className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105 opacity-60 group-hover:opacity-40"
                />
                <div className={`absolute inset-0 bg-gradient-to-br ${project.color} opacity-20 group-hover:opacity-30 transition-opacity`} />
                <div className="absolute inset-x-0 bottom-0 h-3/4 bg-gradient-to-t from-[#0a0a0a] via-[#0a0a0a]/80 to-transparent" />
            </div>

            <div className="relative h-full p-6 flex flex-col justify-end">
                {project.badge && (
                    <div className="mb-auto">
                        <span className="inline-block px-2 py-1 rounded text-[10px] font-bold bg-white/10 border border-white/20 backdrop-blur-md">
                            {project.badge}
                        </span>
                    </div>
                )}

                <h3 className="text-2xl font-bold text-white mb-1 group-hover:text-blue-400 transition-colors">{project.title}</h3>
                <p className="text-sm text-gray-400 line-clamp-2">{project.description}</p>
            </div>
        </motion.div>
    );
}

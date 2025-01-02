import React, { useEffect, useState } from 'react';

const ConfettiAnimation = ({ show, onComplete }) => {
  const [particles, setParticles] = useState([]);

  useEffect(() => {
    if (show) {
      // Create confetti particles
      const newParticles = [];
      const colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#feca57', '#ff9ff3', '#54a0ff'];
      
      for (let i = 0; i < 100; i++) {
        newParticles.push({
          id: i,
          x: Math.random() * window.innerWidth,
          y: -10,
          vx: (Math.random() - 0.5) * 4,
          vy: Math.random() * 3 + 2,
          color: colors[Math.floor(Math.random() * colors.length)],
          rotation: Math.random() * 360,
          rotationSpeed: (Math.random() - 0.5) * 10,
          size: Math.random() * 8 + 4
        });
      }
      
      setParticles(newParticles);
      
      // Animation loop
      const animate = () => {
        setParticles(prevParticles => {
          const updated = prevParticles.map(particle => ({
            ...particle,
            x: particle.x + particle.vx,
            y: particle.y + particle.vy,
            rotation: particle.rotation + particle.rotationSpeed,
            vy: particle.vy + 0.1 // gravity
          })).filter(particle => particle.y < window.innerHeight + 50);
          
          if (updated.length === 0) {
            onComplete();
            return [];
          }
          
          return updated;
        });
      };
      
      const interval = setInterval(animate, 16); // ~60fps
      
      // Cleanup after 3 seconds
      const timeout = setTimeout(() => {
        clearInterval(interval);
        onComplete();
      }, 3000);
      
      return () => {
        clearInterval(interval);
        clearTimeout(timeout);
      };
    }
  }, [show, onComplete]);

  if (!show) return null;

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      width: '100vw',
      height: '100vh',
      pointerEvents: 'none',
      zIndex: 9999,
      overflow: 'hidden'
    }}>
      {particles.map(particle => (
        <div
          key={particle.id}
          style={{
            position: 'absolute',
            left: particle.x,
            top: particle.y,
            width: particle.size,
            height: particle.size,
            backgroundColor: particle.color,
            borderRadius: '50%',
            transform: `rotate(${particle.rotation}deg)`,
            boxShadow: `0 0 6px ${particle.color}`
          }}
        />
      ))}
      
      {/* Congratulations message */}
      <div style={{
        position: 'absolute',
        top: '50%',
        left: '50%',
        transform: 'translate(-50%, -50%)',
        fontSize: '48px',
        fontWeight: 'bold',
        color: '#00ff00',
        textShadow: '2px 2px 4px rgba(0,0,0,0.8)',
        animation: 'pulse 0.5s ease-in-out infinite alternate'
      }}>
        🎉 CONGRATULATIONS! 🎉
        <div style={{
          fontSize: '24px',
          marginTop: '10px',
          color: '#ffff00'
        }}>
          ELD Log Certified Successfully!
        </div>
      </div>
      
      <style jsx>{`
        @keyframes pulse {
          from { transform: translate(-50%, -50%) scale(1); }
          to { transform: translate(-50%, -50%) scale(1.1); }
        }
      `}</style>
    </div>
  );
};

export default ConfettiAnimation;

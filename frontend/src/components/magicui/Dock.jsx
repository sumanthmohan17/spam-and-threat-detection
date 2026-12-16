import React, { createContext, useContext, useRef } from 'react';
import { motion, useMotionValue, useSpring, useTransform } from 'framer-motion';

const DockContext = createContext({
  mousePosition: null,
  orientation: 'vertical',
  magnification: 60,
  distance: 140,
});

export function Dock({
  className = '',
  orientation = 'vertical',
  magnification = 58,
  distance = 140,
  children,
  style = {},
  ...props
}) {
  const mousePosition = useMotionValue(Infinity);
  const containerRef = useRef(null);

  const handleMouseMove = (e) => {
    if (orientation === 'vertical') {
      mousePosition.set(e.clientY);
    } else {
      mousePosition.set(e.clientX);
    }
  };

  const handleMouseLeave = () => {
    mousePosition.set(Infinity);
  };

  return (
    <DockContext.Provider value={{ mousePosition, orientation, magnification, distance }}>
      <motion.div
        ref={containerRef}
        onMouseMove={handleMouseMove}
        onMouseLeave={handleMouseLeave}
        className={`flex ${orientation === 'vertical' ? 'flex-col items-center' : 'flex-row items-end'} ${className}`}
        style={style}
        {...props}
      >
        {children}
      </motion.div>
    </DockContext.Provider>
  );
}

export function DockIcon({
  size = 44,
  magnification: propMag,
  distance: propDist,
  className = '',
  children,
  style = {},
  ...props
}) {
  const ref = useRef(null);
  const { mousePosition, orientation, magnification: ctxMag, distance: ctxDist } = useContext(DockContext);

  const targetMagnification = propMag ?? ctxMag ?? 58;
  const targetDistance = propDist ?? ctxDist ?? 140;

  const distanceCalc = useTransform(mousePosition, (val) => {
    const bounds = ref.current?.getBoundingClientRect() ?? { y: 0, x: 0, height: 0, width: 0 };
    if (orientation === 'vertical') {
      const centerY = bounds.y + bounds.height / 2;
      return val - centerY;
    } else {
      const centerX = bounds.x + bounds.width / 2;
      return val - centerX;
    }
  });

  const sizeTransform = useTransform(
    distanceCalc,
    [-targetDistance, 0, targetDistance],
    [size, targetMagnification, size]
  );

  const springSize = useSpring(sizeTransform, {
    mass: 0.1,
    stiffness: 160,
    damping: 14,
  });

  return (
    <motion.div
      ref={ref}
      style={{
        width: springSize,
        height: springSize,
        ...style,
      }}
      className={`flex items-center justify-center shrink-0 ${className}`}
      {...props}
    >
      {children}
    </motion.div>
  );
}

'use client';

import React, { useState } from 'react';
import styles from './ConciergeForm.module.css';
import { MapPin, Target, Wallet, Star, X, Check, Sparkles } from 'lucide-react';

export default function ConciergeForm() {
  const [budget, setBudget] = useState('$$');
  const [rating, setRating] = useState('4.5');
  const [cuisines, setCuisines] = useState(['Italian', 'Mexican', 'Thai']);

  const toggleCuisine = (c: string) => {
    setCuisines(prev => prev.includes(c) ? prev.filter(x => x !== c) : [...prev, c]);
  };

  const cuisinesList = [
    { name: 'Japanese', img: '/cuisine_japanese_sushi_1775681178337.png' },
    { name: 'Italian', img: '/cuisine_italian_pasta_1775681192970.png' },
    { name: 'Mexican', img: '/cuisine_mexican_tacos_1775681208830.png' },
    { name: 'French', img: '/cuisine_french_crepes_1775681259101.png' },
    { name: 'Indian', img: '/cuisine_italian_pasta_1775681192970.png' }, // Fallback to pasta image since curry failed
    { name: 'Thai', img: '/cuisine_japanese_sushi_1775681178337.png' }, // Fallback to sushi image since fried rice failed
  ];

  return (
    <div className={styles.formContainer}>
      <div className={styles.formGrid}>
        
        {/* Location Card */}
        <div className={`${styles.card} ${styles.locationCard}`}>
          <h2 className={styles.cardTitle}><MapPin className={styles.cardIcon} size={20} /> Current Location</h2>
          <div className={styles.inputWrapper}>
            <input type="text" placeholder="Where are you dining tonight?" className={styles.locationInput} defaultValue="Indiranagar" />
            <button className={styles.targetBtn}><Target size={18} /></button>
          </div>
          <div className={styles.mapVisual}>
            <img src="/minimalist_map_placeholder_1775681111265.png" alt="Map Illustration" className={styles.mapImg} />
          </div>
        </div>

        {/* Budget Card */}
        <div className={`${styles.card} ${styles.budgetCard}`}>
          <h2 className={styles.cardTitle}><Wallet className={styles.cardIcon} size={20} /> Budget Range</h2>
          <div className={styles.budgetOptions}>
            {['$', '$$', '$$$', '$$$$'].map(item => (
              <button 
                key={item} 
                className={`${styles.budgetBtn} ${budget === item ? styles.active : ''}`}
                onClick={() => setBudget(item)}
              >
                {item}
              </button>
            ))}
          </div>
        </div>

        {/* Rating Card */}
        <div className={`${styles.card} ${styles.ratingCard}`}>
          <h2 className={styles.cardTitle}><Star className={styles.cardIcon} size={20} /> Minimum Rating</h2>
          <div className={`${styles.radioOption} ${rating === '4.5' ? styles.active : ''}`} onClick={() => setRating('4.5')}>
            <span>4.5+ Exceptional</span>
            <div className={styles.radioCircle}></div>
          </div>
          <div className={`${styles.radioOption} ${rating === '4.0' ? styles.active : ''}`} onClick={() => setRating('4.0')}>
            <span>4.0+ Highly Rated</span>
            <div className={styles.radioCircle}></div>
          </div>
        </div>

        {/* Cuisines Card */}
        <div className={`${styles.card} ${styles.cuisinesCard}`}>
          <h2 className={styles.cardTitle}><X className={styles.cardIcon} size={20} /> Cuisine Cravings</h2>
          <div className={styles.cuisinesGrid}>
            {cuisinesList.map(c => {
              const active = cuisines.includes(c.name);
              return (
                <div 
                  key={c.name} 
                  className={`${styles.cuisineItem} ${active ? styles.active : ''}`}
                  style={{ backgroundImage: `url(${c.img})`, backgroundSize: 'cover', backgroundPosition: 'center' }}
                  onClick={() => toggleCuisine(c.name)}
                >
                  <div className={styles.cuisineCheck}>
                    <Check size={14} strokeWidth={3} />
                  </div>
                  <span className={styles.cuisineName}>{c.name}</span>
                </div>
              );
            })}
          </div>
        </div>

      </div>

      <div className={styles.submitContainer}>
        <button className={styles.submitBtn}>
          <Sparkles size={20} /> Generate Recommendations
        </button>
      </div>
    </div>
  );
}

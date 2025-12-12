/**
 * Hotel Comparison Component Tests
 * Feature: 001-hotel-chatbot - User Story 2
 *
 * Tests for hotel comparison table component
 */

import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import HotelComparison, { HotelComparisonData } from '../../src/components/organisms/HotelComparison/HotelComparison';

describe('HotelComparison Component', () => {
  describe('Rendering with 2 hotels', () => {
    it('should render comparison table with 2 hotels', () => {
      const hotels: HotelComparisonData[] = [
        {
          name: 'Marriott Downtown',
          rating: 4.5,
          location: 'San Francisco, CA',
          amenities: ['WiFi', 'Pool', 'Gym'],
          priceRange: '$$$ (250-400 USD/night)',
          reviewCount: 1500,
          source: 'Skyscanner',
        },
        {
          name: 'Hilton Garden Inn',
          rating: 4.2,
          location: 'Oakland, CA',
          amenities: ['WiFi', 'Parking'],
          priceRange: '$$ (150-250 USD/night)',
          reviewCount: 890,
          source: 'Google Search',
        },
      ];

      render(<HotelComparison hotels={hotels} />);

      // Check both hotel names are displayed
      expect(screen.getByText('Marriott Downtown')).toBeInTheDocument();
      expect(screen.getByText('Hilton Garden Inn')).toBeInTheDocument();

      // Check ratings are displayed
      expect(screen.getByText(/4\.5/)).toBeInTheDocument();
      expect(screen.getByText(/4\.2/)).toBeInTheDocument();

      // Check locations
      expect(screen.getByText('San Francisco, CA')).toBeInTheDocument();
      expect(screen.getByText('Oakland, CA')).toBeInTheDocument();

      // Check sources
      expect(screen.getByText('Skyscanner')).toBeInTheDocument();
      expect(screen.getByText('Google Search')).toBeInTheDocument();
    });

    it('should display feature labels', () => {
      const hotels: HotelComparisonData[] = [
        {
          name: 'Hotel A',
          rating: 4.0,
          source: 'Skyscanner',
        },
        {
          name: 'Hotel B',
          rating: 4.5,
          source: 'Google Search',
        },
      ];

      render(<HotelComparison hotels={hotels} />);

      // Check all feature labels are present
      expect(screen.getByText('Rating')).toBeInTheDocument();
      expect(screen.getByText('Location')).toBeInTheDocument();
      expect(screen.getByText('Amenities')).toBeInTheDocument();
      expect(screen.getByText('Price Range')).toBeInTheDocument();
      expect(screen.getByText('Reviews')).toBeInTheDocument();
      expect(screen.getByText('Source')).toBeInTheDocument();
    });
  });

  describe('Rendering with 3 hotels', () => {
    it('should render comparison table with 3 hotels', () => {
      const hotels: HotelComparisonData[] = [
        {
          name: 'Marriott Downtown',
          rating: 4.5,
          source: 'Skyscanner',
        },
        {
          name: 'Hilton Garden Inn',
          rating: 4.2,
          source: 'Google Search',
        },
        {
          name: 'Hyatt Regency',
          rating: 4.7,
          source: 'Skyscanner',
        },
      ];

      render(<HotelComparison hotels={hotels} />);

      // Check all three hotel names
      expect(screen.getByText('Marriott Downtown')).toBeInTheDocument();
      expect(screen.getByText('Hilton Garden Inn')).toBeInTheDocument();
      expect(screen.getByText('Hyatt Regency')).toBeInTheDocument();

      // Check all three ratings
      expect(screen.getByText(/4\.5/)).toBeInTheDocument();
      expect(screen.getByText(/4\.2/)).toBeInTheDocument();
      expect(screen.getByText(/4\.7/)).toBeInTheDocument();
    });
  });

  describe('Handling missing data', () => {
    it('should display N/A for missing rating', () => {
      const hotels: HotelComparisonData[] = [
        {
          name: 'Hotel A',
          source: 'Skyscanner',
          // No rating
        },
        {
          name: 'Hotel B',
          rating: 4.5,
          source: 'Google Search',
        },
      ];

      render(<HotelComparison hotels={hotels} />);

      // Should show N/A for missing rating
      const naElements = screen.getAllByText('N/A');
      expect(naElements.length).toBeGreaterThan(0);
    });

    it('should display N/A for missing location', () => {
      const hotels: HotelComparisonData[] = [
        {
          name: 'Hotel A',
          source: 'Skyscanner',
          // No location
        },
        {
          name: 'Hotel B',
          location: 'San Francisco, CA',
          source: 'Google Search',
        },
      ];

      render(<HotelComparison hotels={hotels} />);

      // One hotel has location, one doesn't (should show N/A)
      expect(screen.getByText('San Francisco, CA')).toBeInTheDocument();
      const naElements = screen.getAllByText('N/A');
      expect(naElements.length).toBeGreaterThan(0);
    });

    it('should display N/A for missing amenities', () => {
      const hotels: HotelComparisonData[] = [
        {
          name: 'Hotel A',
          source: 'Skyscanner',
          // No amenities
        },
        {
          name: 'Hotel B',
          amenities: ['WiFi', 'Pool'],
          source: 'Google Search',
        },
      ];

      render(<HotelComparison hotels={hotels} />);

      // Should show N/A for missing amenities
      const naElements = screen.getAllByText('N/A');
      expect(naElements.length).toBeGreaterThan(0);

      // Should show amenities for Hotel B
      expect(screen.getByText('WiFi')).toBeInTheDocument();
      expect(screen.getByText('Pool')).toBeInTheDocument();
    });

    it('should display N/A for missing price range', () => {
      const hotels: HotelComparisonData[] = [
        {
          name: 'Hotel A',
          source: 'Skyscanner',
          // No price range
        },
        {
          name: 'Hotel B',
          priceRange: '$$$ (200-350 USD/night)',
          source: 'Google Search',
        },
      ];

      render(<HotelComparison hotels={hotels} />);

      // Should show N/A for missing price
      const naElements = screen.getAllByText('N/A');
      expect(naElements.length).toBeGreaterThan(0);
    });

    it('should display N/A for missing review count', () => {
      const hotels: HotelComparisonData[] = [
        {
          name: 'Hotel A',
          source: 'Skyscanner',
          // No review count
        },
        {
          name: 'Hotel B',
          reviewCount: 1500,
          source: 'Google Search',
        },
      ];

      render(<HotelComparison hotels={hotels} />);

      // Should show review count for Hotel B
      expect(screen.getByText(/1,500 reviews/)).toBeInTheDocument();

      // Should show N/A for missing review count
      const naElements = screen.getAllByText('N/A');
      expect(naElements.length).toBeGreaterThan(0);
    });
  });

  describe('Amenity display', () => {
    it('should show first 3 amenities and indicate more', () => {
      const hotels: HotelComparisonData[] = [
        {
          name: 'Hotel A',
          amenities: ['WiFi', 'Pool', 'Gym', 'Restaurant', 'Spa'],
          source: 'Skyscanner',
        },
      ];

      render(<HotelComparison hotels={hotels} />);

      // Should show first 3
      expect(screen.getByText('WiFi')).toBeInTheDocument();
      expect(screen.getByText('Pool')).toBeInTheDocument();
      expect(screen.getByText('Gym')).toBeInTheDocument();

      // Should indicate more amenities
      expect(screen.getByText('+2 more')).toBeInTheDocument();
    });

    it('should show all amenities if 3 or fewer', () => {
      const hotels: HotelComparisonData[] = [
        {
          name: 'Hotel A',
          amenities: ['WiFi', 'Pool'],
          source: 'Skyscanner',
        },
      ];

      render(<HotelComparison hotels={hotels} />);

      // Should show both
      expect(screen.getByText('WiFi')).toBeInTheDocument();
      expect(screen.getByText('Pool')).toBeInTheDocument();

      // Should NOT indicate more
      expect(screen.queryByText(/more/)).not.toBeInTheDocument();
    });
  });

  describe('Edge cases', () => {
    it('should render nothing when hotels array is empty', () => {
      const { container } = render(<HotelComparison hotels={[]} />);
      expect(container.firstChild).toBeNull();
    });

    it('should handle hotels with partial data', () => {
      const hotels: HotelComparisonData[] = [
        {
          name: 'Minimal Hotel',
          source: 'Unknown',
          // Only required fields
        },
      ];

      render(<HotelComparison hotels={hotels} />);

      // Should still render with minimal data
      expect(screen.getByText('Minimal Hotel')).toBeInTheDocument();
      expect(screen.getByText('Unknown')).toBeInTheDocument();
    });

    it('should format large review counts with commas', () => {
      const hotels: HotelComparisonData[] = [
        {
          name: 'Hotel A',
          reviewCount: 12345,
          source: 'Skyscanner',
        },
      ];

      render(<HotelComparison hotels={hotels} />);

      // Should format with comma
      expect(screen.getByText(/12,345 reviews/)).toBeInTheDocument();
    });
  });

  describe('Rating display', () => {
    it('should display ratings with star emoji', () => {
      const hotels: HotelComparisonData[] = [
        {
          name: 'Hotel A',
          rating: 4.8,
          source: 'Skyscanner',
        },
      ];

      const { container } = render(<HotelComparison hotels={hotels} />);

      // Should include star emoji in rating display
      expect(container.textContent).toContain('⭐');
      expect(container.textContent).toContain('4.8/5.0');
    });

    it('should format ratings to 1 decimal place', () => {
      const hotels: HotelComparisonData[] = [
        {
          name: 'Hotel A',
          rating: 4.567,
          source: 'Skyscanner',
        },
      ];

      render(<HotelComparison hotels={hotels} />);

      // Should round to 1 decimal
      expect(screen.getByText(/4\.6/)).toBeInTheDocument();
    });
  });
});

import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import App from '../src/App.jsx';

describe('Initial Frontend Environment', () => {
  it('renders the application heading', () => {
    render(<App />);
    expect(
      screen.getByRole('heading', { name: /University Complaint & Feedback Portal/i })
    ).toBeInTheDocument();
  });
});

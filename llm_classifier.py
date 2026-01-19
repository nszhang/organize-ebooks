#!/usr/bin/env python3
"""
LLM-based author classification using GLM API
"""
import os
import logging
import requests
import json
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class GLMClassifier:
    """Classify authors into subjects using GLM API."""

    def __init__(self):
        """Initialize the GLM classifier with API key from environment."""
        self.api_key = os.getenv('GLM_API_KEY')
        self.api_url = os.getenv('GLM_API_URL', 'https://open.bigmodel.cn/api/paas/v4/chat/completions')
        self.enabled = bool(self.api_key)
        self.disabled_permanently = False  # Disable after 429 errors

        if not self.enabled:
            logger.warning("GLM API key not found in environment. LLM classification disabled.")

        # Cache for classifications to avoid repeated API calls
        self._cache = {}

    def _create_prompt(self, author_name: str) -> str:
        """Create a prompt for classifying an author."""
        return f"""Classify the author "{author_name}" into one of these categories:
- Literature (novelists, poets, playwrights, fiction writers)
- Philosophy (philosophers, ethicists, thinkers)
- Mathematics (mathematicians)
- Science (physicists, chemists, biologists, astronomers)
- Technology (computer scientists, programmers, engineers)
- History (historians)
- Politics (politicians, economists, sociologists, political scientists)
- Psychology (psychologists)
- Religion (theologians, religious figures)
- Art (artists, musicians, architects, critics)

Return ONLY the category name (e.g., "Literature", "Philosophy")."""

    def classify_author(self, author_name: str) -> Optional[str]:
        """Classify an author into a subject category using GLM.

        Args:
            author_name: Normalized author name

        Returns:
            Subject category (lowercase) or None if classification fails
        """
        if not self.enabled or self.disabled_permanently:
            return None

        # Check cache first
        if author_name in self._cache:
            return self._cache[author_name]

        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }

            payload = {
                'model': os.getenv('GLM_MODEL', 'glm-4.7'),
                'messages': [
                    {
                        'role': 'user',
                        'content': self._create_prompt(author_name)
                    }
                ],
                'temperature': 0.1,  # Low temperature for consistent results
                'max_tokens': 20
            }

            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                content = data['choices'][0]['message']['content'].strip()

                # Extract just the category name
                content = content.lower().replace('.', '').strip()

                # Map common variations
                category_mapping = {
                    'literature': 'literature',
                    'philosophy': 'philosophy',
                    'mathematics': 'mathematics',
                    'math': 'mathematics',
                    'science': 'science',
                    'physics': 'science',
                    'chemistry': 'science',
                    'biology': 'science',
                    'technology': 'technology',
                    'computer science': 'technology',
                    'history': 'history',
                    'politics': 'politics',
                    'economics': 'politics',
                    'sociology': 'politics',
                    'psychology': 'psychology',
                    'religion': 'religion',
                    'theology': 'religion',
                    'art': 'art',
                    'arts': 'art'
                }

                subject = category_mapping.get(content, None)

                if subject:
                    logger.info(f"LLM classified '{author_name}' as '{subject}'")
                    self._cache[author_name] = subject
                    return subject
                else:
                    logger.warning(f"LLM returned unexpected category for '{author_name}': {content}")
                    return None

            else:
                # Check for 429 (insufficient balance) - permanently disable
                if response.status_code == 429:
                    try:
                        error_data = response.json()
                        error_code = error_data.get('error', {}).get('code')
                        if error_code == '1113':  # Insufficient balance
                            self.disabled_permanently = True
                            logger.warning("GLM API has insufficient balance (error 1113). Disabling LLM classification for this session.")
                            return None
                    except Exception:
                        pass

                logger.error(f"GLM API error {response.status_code}: {response.text}")
                return None

        except requests.RequestException as e:
            logger.error(f"GLM API request failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Error in LLM classification: {e}")
            return None


# Singleton instance
_glm_classifier = None


def get_classifier() -> GLMClassifier:
    """Get or create the singleton GLM classifier instance."""
    global _glm_classifier
    if _glm_classifier is None:
        _glm_classifier = GLMClassifier()
    return _glm_classifier


def classify_author(author_name: str) -> Optional[str]:
    """Classify an author using the GLM API.

    This is a convenience function that uses the singleton classifier.

    Args:
        author_name: Normalized author name

    Returns:
        Subject category (lowercase) or None if classification fails
    """
    classifier = get_classifier()
    return classifier.classify_author(author_name)

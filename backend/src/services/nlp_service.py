"""
Hotel Information Chatbot - NLP Service
Feature: 001-hotel-chatbot

Provides natural language processing for intent extraction and hotel name recognition.
Uses spaCy en_core_web_sm model for fast entity recognition.

Performance target: <500ms per query
"""

import spacy
from typing import List, Tuple
import re

from src.models.query import IntentType
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class NLPService:
    """
    Natural Language Processing service for chatbot queries.

    Uses spaCy for entity recognition and pattern matching for intent classification.
    Optimized for hotel-related queries with <500ms processing time.

    Attributes:
        nlp: Loaded spaCy model (en_core_web_sm)
    """

    def __init__(self) -> None:
        """
        Initialize NLP service and load spaCy model.

        Loads en_core_web_sm model for entity recognition.
        """
        try:
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("spaCy model loaded successfully")
        except OSError:
            logger.error("spaCy model en_core_web_sm not found. Run: python -m spacy download en_core_web_sm")
            raise

        # Patterns for intent classification
        self.comparison_patterns = [
            r'\bcompare\b',
            r'\bvs\b',
            r'\bversus\b',
            r'\bdifference between\b',
            r'\bwhich.*better\b',
            r'\b(and|or)\b.*\bhote[ls]',  # "marriott and hilton"
        ]

        # Patterns for FOLLOW_UP intent detection
        self.follow_up_patterns = [
            # Pronoun references
            r'\b(it|that|this|these|those|they|them)\b',

            # Questions without hotel names that require context
            r'^(what|how|does|is|are)\s+(about|it|that|this)\b',
            r'^tell me more\b',
            r'^what about\b',
            r'^how about\b',
            r'^and\s+(what|how|the)\b',

            # Direct property questions (likely follow-ups)
            r'^(does|is|are)\s+(it|that|this|the hotel|there)\b',
            r'^(what|how)\s+(much|many|about)\b',

            # Location references
            r'\bthere\b',

            # Generic hotel references without specific name
            r'\b(the|that|this)\s+hotel\b(?!\s+[A-Z])',  # "the/that/this hotel" not followed by proper noun
        ]

    def extract_intent(self, text: str) -> Tuple[IntentType, float]:
        """
        Extract intent from user query.

        Classifies query into intent types based on patterns and context.
        Returns confidence score for the classification.

        Args:
            text: User query text

        Returns:
            Tuple[IntentType, float]: (intent_type, confidence_score)

        Raises:
            ValueError: If text is empty

        Example:
            >>> intent, confidence = nlp_service.extract_intent("Compare Marriott and Hilton")
            >>> assert intent == IntentType.HOTEL_COMPARISON
            >>> assert confidence > 0.6
        """
        if not text or not text.strip():
            raise ValueError("Query text cannot be empty")

        text_lower = text.lower().strip()

        # Check for vague hotel queries (too generic to process)
        vague_patterns = [
            r'^(the\s+)?hotel$',  # Just "hotel" or "the hotel"
            r'^(a|an|the)\s+hotel\s*$',  # "a hotel", "an hotel", "the hotel"
            r'^downtown\s*$',  # Just "downtown"
            r'^hotel\s+(in|at|near)\s*$',  # "hotel in", "hotel at", etc. without location
            r'^(tell|show|give)\s+me\s+(about|info|information)\s+(the\s+)?hotel\s*$',  # "tell me about the hotel"
        ]

        for pattern in vague_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                logger.debug(f"Detected CLARIFICATION_NEEDED intent (vague query): {text[:50]}")
                return (IntentType.CLARIFICATION_NEEDED, 0.9)

        # Check for comparison intent
        for pattern in self.comparison_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                hotel_names = self.extract_hotel_names(text)
                if len(hotel_names) > 3:
                    logger.debug(f"Detected CLARIFICATION_NEEDED intent (too many hotels for comparison): {text[:50]}")
                    return (IntentType.CLARIFICATION_NEEDED, 0.9)
                if len(hotel_names) >= 2:
                    logger.debug(f"Detected HOTEL_COMPARISON intent: {text[:50]}")
                    return (IntentType.HOTEL_COMPARISON, 0.9)

        # Check for follow-up intent (but only if no hotel names detected)
        # Follow-ups refer to context, so they shouldn't have explicit hotel names
        hotel_names_for_followup = self.extract_hotel_names(text)
        if len(hotel_names_for_followup) == 0:
            for pattern in self.follow_up_patterns:
                if re.search(pattern, text_lower, re.IGNORECASE):
                    logger.debug(f"Detected FOLLOW_UP intent: {text[:50]}")
                    return (IntentType.FOLLOW_UP, 0.8)

        # Check for single hotel info
        hotel_names = self.extract_hotel_names(text)
        if len(hotel_names) >= 1:
            # Has explicit hotel request keywords
            if any(keyword in text_lower for keyword in [
                'tell me', 'show me', 'about', 'information', 'info', 'details'
            ]):
                logger.debug(f"Detected SINGLE_HOTEL_INFO intent: {text[:50]}")
                return (IntentType.SINGLE_HOTEL_INFO, 0.85)

            # Just hotel name mentioned
            if len(text.split()) <= 10:  # Short query with hotel name
                logger.debug(f"Detected SINGLE_HOTEL_INFO intent (short query): {text[:50]}")
                return (IntentType.SINGLE_HOTEL_INFO, 0.75)

        # Check if query is too vague/short
        if len(text.split()) <= 2:
            logger.debug(f"Detected CLARIFICATION_NEEDED intent (too short): {text[:50]}")
            return (IntentType.CLARIFICATION_NEEDED, 0.5)

        # Check if query contains hotel-related keywords
        hotel_keywords = ['hotel', 'inn', 'resort', 'motel', 'lodge', 'suites']
        has_hotel_keyword = any(keyword in text_lower for keyword in hotel_keywords)

        if not has_hotel_keyword and not hotel_names:
            logger.debug(f"Detected UNKNOWN intent (no hotel context): {text[:50]}")
            return (IntentType.UNKNOWN, 0.7)

        # Default to clarification if uncertain
        logger.debug(f"Detected CLARIFICATION_NEEDED intent (uncertain): {text[:50]}")
        return (IntentType.CLARIFICATION_NEEDED, 0.4)

    def extract_hotel_names(self, text: str) -> List[str]:
        """
        Extract hotel names from user query.

        Uses spaCy NER to identify organization names and pattern matching
        for common hotel brand names.

        Args:
            text: User query text

        Returns:
            List[str]: List of extracted hotel names (may be empty)

        Example:
            >>> names = nlp_service.extract_hotel_names("Compare Marriott Downtown and Hilton")
            >>> assert "Marriott Downtown" in names
        """
        if not text or not text.strip():
            return []

        hotel_names = []

        # Process with spaCy
        doc = self.nlp(text)

        # First, look for explicit "hotel" mentions with surrounding context
        text_lower = text.lower()
        hotel_pattern = r'\b(\w+(?:\s+\w+){0,4})\s+hotel\b|\bhotel\s+(\w+(?:\s+\w+){0,4})\b'
        hotel_matches = re.finditer(hotel_pattern, text_lower, re.IGNORECASE)

        for match in hotel_matches:
            # Get the hotel name (either before or after "hotel")
            hotel_name = match.group(1) or match.group(2)
            if hotel_name:
                # Skip generic references like "that hotel", "this hotel", "the hotel"
                # Also skip question-word + generic-reference patterns like "what about that"
                name_lower = hotel_name.strip().lower()
                generic_words = {'that', 'this', 'the', 'a', 'an', 'what', 'about', 'how', 'does', 'is', 'are'}
                name_words = set(name_lower.split())

                # If ALL words in the hotel name are generic words, skip it
                if name_words.issubset(generic_words):
                    continue

                # Get the original case version from the text
                start_idx = match.start()
                end_idx = match.end()
                original_text = text[start_idx:end_idx].strip()
                hotel_names.append(original_text)

        # Extract ORG and FAC entities (but NOT pure GPE which are just locations)
        for ent in doc.ents:
            if ent.label_ in ["ORG", "FAC"]:  # Organization, Facility only
                # Check if this looks like a hotel (not already captured)
                if not any(hotel.lower() in ent.text.lower() or ent.text.lower() in hotel.lower()
                          for hotel in hotel_names):
                    hotel_names.append(ent.text)

        # Known hotel brand patterns
        hotel_brands = [
            r'\b(marriott|hilton|hyatt|sheraton|westin|holiday inn|best western|'
            r'doubletree|hampton|embassy|courtyard|fairfield|residence inn|'
            r'springhill|towneplace|aloft|element|four seasons|ritz carlton|'
            r'w hotel|st regis|luxury collection|conrad|waldorf astoria|'
            r'raffles|intercontinental|crowne plaza|holiday inn express|'
            r'radisson|ramada|comfort inn|quality inn|econo lodge|super 8|'
            r'days inn|la quinta|motel 6|red roof|travelodge|wyndham|'
            r'mandarin oriental|peninsula|shangri-la|aman|belmond|rosewood|'
            r'sofitel|novotel|ibis|mercure|pullman|accor|swissotel|'
            r'kempinski|okura|nikko|prince hotel|park hyatt|grand hyatt)\b'
        ]

        for brand_pattern in hotel_brands:
            matches = re.finditer(brand_pattern, text, re.IGNORECASE)
            for match in matches:
                # Try to get surrounding context (e.g., "Marriott Downtown")
                start = max(0, match.start() - 20)
                end = min(len(text), match.end() + 30)
                context = text[start:end].strip()

                # Extract the brand and nearby words
                words = context.split()
                brand_words = match.group().split()

                # Find brand position in context words
                brand_found = False
                hotel_name_parts = []

                for i, word in enumerate(words):
                    if word.lower() in [w.lower() for w in brand_words]:
                        brand_found = True
                        # Include brand and 1-2 words after
                        hotel_name_parts = words[i:min(i+3, len(words))]
                        break

                if brand_found and hotel_name_parts:
                    hotel_name = ' '.join(hotel_name_parts)
                    # Clean up
                    hotel_name = re.sub(r'[,.]$', '', hotel_name)
                    if hotel_name and hotel_name not in hotel_names:
                        hotel_names.append(hotel_name)

        # Remove duplicates while preserving order
        unique_names = []
        seen = set()
        for name in hotel_names:
            name_lower = name.lower()
            if name_lower not in seen:
                unique_names.append(name)
                seen.add(name_lower)

        logger.debug(f"Extracted hotel names from '{text[:50]}': {unique_names}")

        return unique_names

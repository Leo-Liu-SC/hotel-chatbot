"""
Hotel Information Chatbot - Conversation Service
Feature: 001-hotel-chatbot

Orchestrates the complete conversation flow:
- NLP intent extraction
- Hotel information retrieval
- Session management
- Response formatting with markdown

This is the main service that ties everything together.
"""

import re
import time
from enum import Enum
from typing import Optional, Callable
from uuid import UUID, uuid4
from datetime import datetime

from src.models.query import Query, IntentType
from src.models.conversation import Conversation, MessageRole
from src.models.response import Response, DataSourceEntry, SourceType
from src.models.hotel import Hotel, DataSource
from src.services.nlp_service import NLPService
from src.services.hotel_service import HotelService
from src.repositories.session_repository import SessionRepository
from src.repositories.redis_client import get_redis_client
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class QuestionType(Enum):
    """Types of specific questions users can ask about hotels."""
    AMENITIES = "amenities"
    PRICE = "price"
    LOCATION = "location"
    RATING = "rating"
    CONTACT = "contact"
    ALL = "all"


class ConversationService:
    """
    Main conversation orchestration service.

    Coordinates all chatbot operations:
    - User message processing
    - Intent classification
    - Hotel data retrieval
    - Response generation
    - Session management

    Attributes:
        nlp_service: NLP service for intent extraction
        hotel_service: Hotel data retrieval service
        session_repository: Session management repository
    """

    def __init__(self) -> None:
        """Initialize conversation service with dependencies."""
        self.nlp_service = NLPService()
        self.hotel_service = HotelService()

        # Session repository will be initialized async
        self.session_repository: Optional[SessionRepository] = None

        logger.info("ConversationService initialized")

    async def _ensure_session_repository(self) -> SessionRepository:
        """
        Ensure session repository is initialized.

        Returns:
            SessionRepository: Initialized session repository
        """
        if self.session_repository is None:
            redis_client = await get_redis_client()
            self.session_repository = SessionRepository(redis_client)

        return self.session_repository

    async def process_message(
        self, message: str, session_id: Optional[UUID] = None
    ) -> Response:
        """
        Process a user message and generate a response.

        Main conversation flow:
        1. Get or create session
        2. Extract intent and entities
        3. Retrieve hotel information
        4. Format response
        5. Update session
        6. Return response

        Args:
            message: User's message text
            session_id: Optional existing session ID

        Returns:
            Response: Generated response with hotels and sources

        Example:
            >>> response = await conv_service.process_message(
            ...     "Tell me about Marriott Downtown"
            ... )
            >>> assert response.content
            >>> assert response.session_id
        """
        start_time = time.time()

        # Validate message
        if not message or not message.strip():
            raise ValueError("Message cannot be empty")

        message = message.strip()

        logger.info(
            f"Processing message: '{message[:50]}...'",
            extra={"message_length": len(message), "session_id": str(session_id)},
        )

        # Step 1: Get or create session
        session_repo = await self._ensure_session_repository()
        conversation = await session_repo.get_or_create_session(session_id)

        # Check exchange limit
        if conversation.is_exchange_limit_reached():
            return await self._generate_limit_reached_response(conversation, start_time)

        # Step 2: Extract intent and entities
        try:
            intent, confidence = self.nlp_service.extract_intent(message)
            hotel_names = self.nlp_service.extract_hotel_names(message)

            logger.info(
                f"Intent: {intent.value}, Confidence: {confidence:.2f}, Hotels: {hotel_names}",
                extra={
                    "intent": intent.value,
                    "confidence": confidence,
                    "hotel_count": len(hotel_names),
                },
            )

        except Exception as e:
            logger.error(f"NLP extraction failed: {e}", exc_info=True)
            return await self._generate_error_response(
                conversation, "I'm having trouble understanding your request.", start_time
            )

        # Add user message to conversation
        conversation.add_message(MessageRole.USER, message)

        # Step 3: Handle different intents
        if intent == IntentType.SINGLE_HOTEL_INFO:
            response = await self._handle_single_hotel_info(
                conversation, hotel_names, start_time
            )
        elif intent == IntentType.HOTEL_COMPARISON:
            response = await self._handle_hotel_comparison(
                conversation, hotel_names, start_time
            )
        elif intent == IntentType.FOLLOW_UP:
            response = await self._handle_follow_up(
                conversation, message, start_time
            )
        elif intent == IntentType.CLARIFICATION_NEEDED:
            response = await self._handle_clarification_needed(
                conversation, message, start_time
            )
        elif intent == IntentType.UNKNOWN:
            response = await self._handle_unknown(conversation, start_time)
        else:
            response = await self._generate_error_response(
                conversation, "I'm not sure how to help with that.", start_time
            )

        # Step 4: Add assistant message and update session
        conversation.add_message(MessageRole.ASSISTANT, response.content)
        await session_repo.update_session(conversation)

        logger.info(
            f"Response generated in {response.response_time_ms}ms",
            extra={
                "response_time_ms": response.response_time_ms,
                "session_id": str(conversation.session_id),
            },
        )

        return response

    async def _handle_single_hotel_info(
        self, conversation: Conversation, hotel_names: list[str], start_time: float
    ) -> Response:
        """Handle SINGLE_HOTEL_INFO intent."""
        if not hotel_names:
            return await self._generate_error_response(
                conversation,
                "I couldn't identify which hotel you're asking about. Could you please specify the hotel name?",
                start_time,
            )

        hotel_name = hotel_names[0]

        # Retrieve hotel information
        hotel = await self.hotel_service.get_hotel_info(hotel_name)

        if not hotel:
            return await self._generate_hotel_not_found_response(
                conversation, hotel_name, start_time
            )

        # Format response
        content = self._format_single_hotel_response(hotel)

        # Build response object
        response_time_ms = int((time.time() - start_time) * 1000)

        response = Response(
            response_id=f"resp-{uuid4()}",
            query_id=uuid4(),
            session_id=conversation.session_id,
            content=content,
            hotels_included=[hotel.hotel_id],
            data_sources=[
                DataSourceEntry(
                    source_type=SourceType(hotel.data_source.value),
                    hotel_name=hotel.name,
                    retrieved_at=hotel.retrieved_at,
                    reliability_score=0.95 if hotel.data_source == DataSource.SKYSCANNER else 0.85,
                )
            ],
            confidence_score=0.9,
            generated_at=datetime.utcnow(),
            response_time_ms=response_time_ms,
        )

        # Update conversation context
        conversation.update_context(last_mentioned_hotels=[hotel.name])

        return response

    async def _handle_hotel_comparison(
        self, conversation: Conversation, hotel_names: list[str], start_time: float
    ) -> Response:
        """Handle HOTEL_COMPARISON intent (User Story 2)."""
        # Validate hotel count (2-3 hotels)
        if len(hotel_names) < 2:
            return await self._generate_error_response(
                conversation,
                "I need at least 2 hotels to compare. Please specify which hotels you'd like to compare.",
                start_time,
            )

        if len(hotel_names) > 3:
            return await self._generate_error_response(
                conversation,
                "I can only compare up to 3 hotels at a time. Please select 2-3 hotels to compare.",
                start_time,
            )

        # Retrieve multiple hotels
        hotels = await self.hotel_service.get_multiple_hotels(hotel_names)

        # Check if we found any hotels
        if not hotels:
            hotel_list = ", ".join(hotel_names)
            return await self._generate_error_response(
                conversation,
                f"I couldn't find information for any of the hotels: {hotel_list}. "
                "Please check the names and try again.",
                start_time,
            )

        # Format comparison response
        content = self._format_comparison_response(hotels, hotel_names)

        # Build response object
        response_time_ms = int((time.time() - start_time) * 1000)

        # Collect data sources from all hotels
        data_sources = []
        for hotel in hotels:
            data_sources.append(
                DataSourceEntry(
                    source_type=SourceType(hotel.data_source.value),
                    hotel_name=hotel.name,
                    retrieved_at=hotel.retrieved_at,
                    reliability_score=0.95 if hotel.data_source == DataSource.SKYSCANNER else 0.85,
                )
            )

        response = Response(
            response_id=f"resp-{uuid4()}",
            query_id=uuid4(),
            session_id=conversation.session_id,
            content=content,
            hotels_included=[hotel.hotel_id for hotel in hotels],
            data_sources=data_sources,
            confidence_score=0.9,
            generated_at=datetime.utcnow(),
            response_time_ms=response_time_ms,
        )

        # Update conversation context
        conversation.update_context(last_mentioned_hotels=[hotel.name for hotel in hotels])

        return response

    async def _handle_follow_up(
        self, conversation: Conversation, message: str, start_time: float
    ) -> Response:
        """Handle FOLLOW_UP intent using conversation context."""
        last_hotels = conversation.current_context.last_mentioned_hotels

        if not last_hotels:
            return await self._generate_error_response(
                conversation,
                "I'm not sure what you're referring to. Could you please specify which hotel?",
                start_time,
            )

        # Use context from last mentioned hotel
        return await self._generate_contextual_response(
            conversation, last_hotels[0], message, start_time
        )

    async def _handle_clarification_needed(
        self, conversation: Conversation, message: str, start_time: float
    ) -> Response:
        """Handle CLARIFICATION_NEEDED intent."""
        # Check if message was attempting comparison with too many hotels
        hotel_names = self.nlp_service.extract_hotel_names(message)
        if len(hotel_names) > 3 and any(pattern in message.lower() for pattern in ['compare', 'vs', 'versus']):
            content = (
                "I can compare up to 3 hotels at a time. "
                "You've mentioned more than 3 hotels. Please select 2-3 hotels you'd like to compare.\n\n"
                "For example:\n"
                "- 'Compare Marriott and Hilton'\n"
                "- 'Compare Marriott, Hilton, and Hyatt'"
            )
        else:
            content = (
                "I'd like to help you with hotel information! Could you please provide more details?\n\n"
                "For example, you can ask:\n"
                "- 'Tell me about the Marriott Downtown'\n"
                "- 'What amenities does the Hilton have?'\n"
                "- 'Compare Marriott and Hilton'"
            )

        response_time_ms = int((time.time() - start_time) * 1000)

        return Response(
            response_id=f"resp-{uuid4()}",
            query_id=uuid4(),
            session_id=conversation.session_id,
            content=content,
            hotels_included=[],
            data_sources=[],
            confidence_score=0.5,
            generated_at=datetime.utcnow(),
            response_time_ms=response_time_ms,
        )

    async def _handle_unknown(
        self, conversation: Conversation, start_time: float
    ) -> Response:
        """Handle UNKNOWN intent."""
        content = (
            "I'm sorry, but I can only help with hotel-related questions.\n\n"
            "I can provide information about hotels, their amenities, locations, and more. "
            "Try asking about a specific hotel!"
        )

        response_time_ms = int((time.time() - start_time) * 1000)

        return Response(
            response_id=f"resp-{uuid4()}",
            query_id=uuid4(),
            session_id=conversation.session_id,
            content=content,
            hotels_included=[],
            data_sources=[],
            confidence_score=0.7,
            generated_at=datetime.utcnow(),
            response_time_ms=response_time_ms,
        )

    def _format_comparison_response(self, hotels: list[Hotel], requested_names: list[str]) -> str:
        """
        Format hotel comparison as markdown table.

        Args:
            hotels: List of hotels to compare (1-3 hotels)
            requested_names: Original requested hotel names

        Returns:
            str: Markdown formatted comparison table
        """
        lines = []

        # Header
        lines.append("## Hotel Comparison\n")

        # Check if any hotels were not found
        found_names = {hotel.name.lower() for hotel in hotels}
        not_found = [name for name in requested_names if name.lower() not in found_names]

        if not_found:
            lines.append(f"**Note**: Could not find information for: {', '.join(not_found)}\n")

        # Build table header
        header = "| Feature |"
        separator = "|---------|"
        for hotel in hotels:
            header += f" {hotel.name} |"
            separator += "---------|"

        lines.append(header)
        lines.append(separator)

        # Rating row
        rating_row = "| **Rating** |"
        for hotel in hotels:
            if hotel.rating:
                rating_row += f" {hotel.rating:.1f}/5.0 |"
            else:
                rating_row += " N/A |"
        lines.append(rating_row)

        # Location row
        location_row = "| **Location** |"
        for hotel in hotels:
            if hotel.location:
                location_parts = []
                if hotel.location.city:
                    location_parts.append(hotel.location.city)
                if hotel.location.state_province:
                    location_parts.append(hotel.location.state_province)
                if location_parts:
                    location_row += f" {', '.join(location_parts)} |"
                elif hotel.location.address:
                    location_row += f" {hotel.location.address} |"
                else:
                    location_row += " N/A |"
            else:
                location_row += " N/A |"
        lines.append(location_row)

        # Amenities row
        amenities_row = "| **Amenities** |"
        for hotel in hotels:
            if hotel.amenities:
                # Show first 3 amenities
                amenities_display = ", ".join(hotel.amenities[:3])
                if len(hotel.amenities) > 3:
                    amenities_display += f", +{len(hotel.amenities) - 3} more"
                amenities_row += f" {amenities_display} |"
            else:
                amenities_row += " N/A |"
        lines.append(amenities_row)

        # Price range row
        price_row = "| **Price Range** |"
        for hotel in hotels:
            if hotel.price_range:
                price_row += f" {hotel.price_range} |"
            else:
                price_row += " N/A |"
        lines.append(price_row)

        # Review count row
        review_row = "| **Reviews** |"
        for hotel in hotels:
            if hotel.review_count:
                review_row += f" {hotel.review_count:,} reviews |"
            else:
                review_row += " N/A |"
        lines.append(review_row)

        # Data source row
        source_row = "| **Source** |"
        for hotel in hotels:
            source_name = "Skyscanner" if hotel.data_source == DataSource.SKYSCANNER else "Google Search"
            source_row += f" {source_name} |"
        lines.append(source_row)

        lines.append("")

        # Add retrieval timestamp
        lines.append("_Information retrieved from multiple sources and may be cached._")

        return "\n".join(lines)

    def _format_single_hotel_response(self, hotel: Hotel) -> str:
        """Format hotel information as markdown response."""
        lines = []

        # Title with rating
        if hotel.rating:
            lines.append(f"**{hotel.name}** (⭐ {hotel.rating:.1f}/5.0)")
        else:
            lines.append(f"**{hotel.name}**")

        lines.append("")

        # Location
        if hotel.location:
            if hotel.location.address:
                lines.append(f"📍 {hotel.location.address}")
                if hotel.location.city:
                    lines[-1] += f", {hotel.location.city}"
                if hotel.location.state_province:
                    lines[-1] += f", {hotel.location.state_province}"
                lines.append("")

        # Amenities
        if hotel.amenities:
            lines.append(f"🏨 **Amenities**: {', '.join(hotel.amenities)}")
            lines.append("")

        # Price range
        if hotel.price_range:
            lines.append(f"💵 **Price Range**: {hotel.price_range}")
            lines.append("")

        # Contact info
        if hotel.contact_info and hotel.contact_info.phone:
            lines.append(f"📞 **Contact**: {hotel.contact_info.phone}")
            lines.append("")

        # Source attribution
        source_name = "Skyscanner" if hotel.data_source == DataSource.SKYSCANNER else "Google Search"
        minutes_ago = int((datetime.utcnow() - hotel.retrieved_at).total_seconds() / 60)
        if minutes_ago == 0:
            time_str = "just now"
        elif minutes_ago == 1:
            time_str = "1 minute ago"
        elif minutes_ago < 60:
            time_str = f"{minutes_ago} minutes ago"
        else:
            hours_ago = minutes_ago // 60
            time_str = f"{hours_ago} hour{'s' if hours_ago > 1 else ''} ago"

        lines.append(f"_Source: {source_name} (retrieved {time_str})_")

        return "\n".join(lines)

    async def _generate_hotel_not_found_response(
        self, conversation: Conversation, hotel_name: str, start_time: float
    ) -> Response:
        """Generate response when hotel is not found."""
        content = (
            f"I couldn't find information about '{hotel_name}'. "
            "The hotel might not be available in our sources, or the name might be slightly different.\n\n"
            "Please check the spelling or try searching with more details (e.g., include the city or full name)."
        )

        response_time_ms = int((time.time() - start_time) * 1000)

        return Response(
            response_id=f"resp-{uuid4()}",
            query_id=uuid4(),
            session_id=conversation.session_id,
            content=content,
            hotels_included=[],
            data_sources=[],
            confidence_score=0.8,
            generated_at=datetime.utcnow(),
            response_time_ms=response_time_ms,
        )

    async def _generate_error_response(
        self, conversation: Conversation, error_message: str, start_time: float
    ) -> Response:
        """Generate generic error response."""
        response_time_ms = int((time.time() - start_time) * 1000)

        return Response(
            response_id=f"resp-{uuid4()}",
            query_id=uuid4(),
            session_id=conversation.session_id,
            content=error_message,
            hotels_included=[],
            data_sources=[],
            confidence_score=0.5,
            generated_at=datetime.utcnow(),
            response_time_ms=response_time_ms,
        )

    async def _generate_limit_reached_response(
        self, conversation: Conversation, start_time: float
    ) -> Response:
        """Generate response when exchange limit is reached."""
        content = (
            "We've reached the maximum of 20 exchanges for this conversation. "
            "Please start a new conversation to continue!"
        )

        response_time_ms = int((time.time() - start_time) * 1000)

        return Response(
            response_id=f"resp-{uuid4()}",
            query_id=uuid4(),
            session_id=conversation.session_id,
            content=content,
            hotels_included=[],
            data_sources=[],
            confidence_score=1.0,
            generated_at=datetime.utcnow(),
            response_time_ms=response_time_ms,
        )

    # Question type detection patterns
    QUESTION_PATTERNS = {
        QuestionType.AMENITIES: [
            r'\b(amenities|amenity|facilities|facility|features)\b',
            r'\b(what does|what do).*(have|offer)\b',
            r'\b(pool|gym|wifi|parking|restaurant|spa|breakfast)\b',
        ],
        QuestionType.PRICE: [
            r'\b(price|cost|expensive|cheap|rate|rates|pricing|fee|fees)\b',
            r'\bhow much\b',
        ],
        QuestionType.LOCATION: [
            r'\b(where|location|address|located|situated|find|directions|city|area)\b',
        ],
        QuestionType.RATING: [
            r'\b(rating|rate|review|reviews|reviewed|quality|score|stars)\b',
            r'\bhow good\b',
        ],
        QuestionType.CONTACT: [
            r'\b(contact|phone|number|email|call|reach)\b',
        ],
    }

    def _detect_question_type(self, message: str) -> QuestionType:
        """
        Detect what specific information the user is asking about.

        Uses regex patterns to match question types. Returns the first matching
        type or ALL if no specific pattern matches.

        Args:
            message: User's follow-up question

        Returns:
            QuestionType: The detected question type
        """
        message_lower = message.lower()

        # Check each question type pattern
        for question_type, patterns in self.QUESTION_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, message_lower, re.IGNORECASE):
                    return question_type

        # Default to showing all information
        return QuestionType.ALL

    def _format_amenities(self, hotel: Hotel) -> str:
        """Format amenities information."""
        if hotel.amenities:
            return f"**{hotel.name}** offers the following amenities:\n\n🏨 {', '.join(hotel.amenities)}"
        return f"I don't have specific amenity information for **{hotel.name}** at the moment."

    def _format_price(self, hotel: Hotel) -> str:
        """Format price information."""
        if hotel.price_range:
            return f"**{hotel.name}** price range:\n\n💵 {hotel.price_range}"
        return f"I don't have pricing information for **{hotel.name}** at the moment."

    def _format_location(self, hotel: Hotel) -> str:
        """Format location information."""
        if not hotel.location:
            return f"I don't have location information for **{hotel.name}** at the moment."

        lines = [f"**{hotel.name}** is located at:", ""]
        location_parts = []

        if hotel.location.address:
            location_parts.append(f"📍 {hotel.location.address}")
        if hotel.location.city:
            city_line = f"   {hotel.location.city}"
            if hotel.location.state_province:
                city_line += f", {hotel.location.state_province}"
            location_parts.append(city_line)
        if hotel.location.postal_code:
            location_parts.append(f"   {hotel.location.postal_code}")
        if hotel.location.country:
            location_parts.append(f"   {hotel.location.country}")

        lines.extend(location_parts)
        return "\n".join(lines)

    def _format_rating(self, hotel: Hotel) -> str:
        """Format rating information."""
        lines = [f"**{hotel.name}** rating:", ""]

        if hotel.rating:
            lines.append(f"⭐ {hotel.rating:.1f}/5.0")
        else:
            lines.append("⭐ Rating not available")

        if hotel.review_count:
            lines.append(f"📊 Based on {hotel.review_count:,} reviews")

        return "\n".join(lines)

    def _format_contact(self, hotel: Hotel) -> str:
        """Format contact information."""
        if not hotel.contact_info or not (hotel.contact_info.phone or hotel.contact_info.email):
            return f"I don't have contact information for **{hotel.name}** at the moment."

        lines = [f"**{hotel.name}** contact information:", ""]

        if hotel.contact_info.phone:
            lines.append(f"📞 {hotel.contact_info.phone}")
        if hotel.contact_info.email:
            lines.append(f"✉️ {hotel.contact_info.email}")
        if hotel.contact_info.website:
            lines.append(f"🌐 {hotel.contact_info.website}")

        return "\n".join(lines)

    def _format_targeted_response(self, hotel: Hotel, question_type: QuestionType) -> str:
        """
        Format hotel response based on specific question type.

        Uses a dispatch pattern to route to specific formatting methods.

        Args:
            hotel: Hotel information
            question_type: Type of information requested

        Returns:
            str: Targeted response with only requested information
        """
        # Dispatch to specific formatters
        formatters = {
            QuestionType.AMENITIES: self._format_amenities,
            QuestionType.PRICE: self._format_price,
            QuestionType.LOCATION: self._format_location,
            QuestionType.RATING: self._format_rating,
            QuestionType.CONTACT: self._format_contact,
        }

        if question_type in formatters:
            content = formatters[question_type](hotel)
            # Add source attribution
            source_name = "Skyscanner" if hotel.data_source == DataSource.SKYSCANNER else "Google Search"
            return f"{content}\n\n_Source: {source_name}_"

        # Default: return full information
        return self._format_single_hotel_response(hotel)

    async def _generate_contextual_response(
        self, conversation: Conversation, hotel_name: str, message: str, start_time: float
    ) -> Response:
        """
        Generate response for follow-up questions using context.

        Detects what specific information the user is asking for and provides
        targeted responses instead of all hotel details.

        Args:
            conversation: Current conversation context
            hotel_name: Name of hotel from context
            message: User's follow-up message
            start_time: Request start timestamp

        Returns:
            Response: Formatted response with targeted information
        """
        # Retrieve hotel information for the referenced hotel
        hotel = await self.hotel_service.get_hotel_info(hotel_name)

        if not hotel:
            return await self._generate_hotel_not_found_response(
                conversation, hotel_name, start_time
            )

        # Detect what specific information is being asked
        question_type = self._detect_question_type(message)

        logger.debug(
            f"Detected question type '{question_type.value}' for message: {message[:50]}",
            extra={"question_type": question_type.value, "hotel_name": hotel_name}
        )

        # Format response based on question type
        if question_type != QuestionType.ALL:
            # Targeted response
            content = self._format_targeted_response(hotel, question_type)
        else:
            # Full response (for general questions)
            content = f"Based on our previous discussion about **{hotel_name}**:\n\n"
            content += self._format_single_hotel_response(hotel)

        # Build response object
        response_time_ms = int((time.time() - start_time) * 1000)

        response = Response(
            response_id=f"resp-{uuid4()}",
            query_id=uuid4(),
            session_id=conversation.session_id,
            content=content,
            hotels_included=[hotel.hotel_id],
            data_sources=[
                DataSourceEntry(
                    source_type=SourceType(hotel.data_source.value),
                    hotel_name=hotel.name,
                    retrieved_at=hotel.retrieved_at,
                    reliability_score=0.95 if hotel.data_source == DataSource.SKYSCANNER else 0.85,
                )
            ],
            confidence_score=0.85,
            generated_at=datetime.utcnow(),
            response_time_ms=response_time_ms,
        )

        return response

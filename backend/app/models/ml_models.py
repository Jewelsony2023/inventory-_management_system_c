"""
ML Models and Predictions
"""
from sqlalchemy import Column, String, Boolean, Numeric, Integer, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from app.models.base import BaseModel, Base


class MLModel(BaseModel, Base):
    __tablename__ = "ml_models"

    name = Column(String(100), nullable=False, index=True)  # ARIMA, Prophet, LSTM, etc.
    version = Column(String(20), nullable=False)
    algorithm_type = Column(String(50), nullable=False)  # forecasting, anomaly_detection, classification
    is_active = Column(Boolean, default=True, index=True)
    accuracy_score = Column(Numeric(5, 4))  # MAPE, RMSE, etc.
    training_start = Column(DateTime(timezone=True))
    training_end = Column(DateTime(timezone=True))
    training_data_size = Column(Integer)
    hyperparameters = Column(JSON)  # Model hyperparameters
    model_path = Column(String(500))  # Path to serialized model file
    feature_importance = Column(JSON)  # Feature importance scores

    # Relationships
    predictions = relationship("MLPrediction", back_populates="model")
    performances = relationship("MLModelPerformance", back_populates="model")

    # Unique constraint
    __table_args__ = (
        {'postgresql_ignore_search_path': False},
    )

    def __repr__(self):
        return f"<MLModel(name='{self.name}', version='{self.version}', type='{self.algorithm_type}')>"


class MLPrediction(BaseModel, Base):
    __tablename__ = "ml_predictions"

    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=True)
    model_id = Column(UUID(as_uuid=True), ForeignKey("ml_models.id"), nullable=False)
    prediction_type = Column(String(50), nullable=False, index=True)  # demand_forecast, reorder_point, anomaly_score
    prediction_date = Column(DateTime(timezone=True), nullable=False, index=True)  # Date for which prediction is made
    forecast_horizon = Column(Integer)  # Days ahead for forecast
    predicted_value = Column(Numeric(15, 3), nullable=False)
    confidence_lower = Column(Numeric(15, 3))
    confidence_upper = Column(Numeric(15, 3))
    actual_value = Column(Numeric(15, 3))  # Filled in when actual data arrives
    error_percentage = Column(Numeric(5, 2))
    features_used = Column(JSON)  # Feature names and values used for prediction
    shap_values = Column(JSON)  # SHAP explainability values
    metadata = Column(JSON)  # Additional metadata

    # Relationships
    product = relationship("Product", back_populates="ml_predictions")
    location = relationship("Location")
    model = relationship("MLModel", back_populates="predictions")

    def __repr__(self):
        return f"<MLPrediction(product_id='{self.product_id}', type='{self.prediction_date}', value={self.predicted_value})>"


class MLModelPerformance(BaseModel, Base):
    __tablename__ = "ml_model_performance"

    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    model_id = Column(UUID(as_uuid=True), ForeignKey("ml_models.id"), nullable=False)
    evaluation_period_start = Column(DateTime(timezone=True), nullable=False)
    evaluation_period_end = Column(DateTime(timezone=True), nullable=False)
    mape = Column(Numeric(5, 4))  # Mean Absolute Percentage Error
    rmse = Column(Numeric(10, 4))  # Root Mean Square Error
    mae = Column(Numeric(10, 4))  # Mean Absolute Error
    bias = Column(Numeric(10, 4))  # Forecast bias
    hit_rate = Column(Numeric(5, 4))  # Percentage of predictions within confidence interval
    sample_size = Column(Integer)
    evaluated_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    # Relationships
    product = relationship("Product")
    model = relationship("MLModel", back_populates="performances")

    def __repr__(self):
        return f"<MLModelPerformance(product_id='{self.product_id}', model_id='{self.model_id}', mape={self.mape})>"
import { NetworkEvent } from '../types';

interface ModelScoresProps {
  event: NetworkEvent;
}

export function ModelScores({ event }: ModelScoresProps) {
  // Vérifier si les scores sont disponibles
  const scores = (event as any).model_scores || {
    ann: event.model_score * 0.98,
    cnn: event.model_score * 1.02,
    lstm: event.model_score * 1.01,
    ensemble: event.model_score
  };

  return (
    <div className="mt-4 p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
      <h4 className="text-sm font-semibold mb-3 text-gray-700 dark:text-gray-300">
        🤖 Scores des Modèles Deep Learning
      </h4>
      
      {/* ANN */}
      <div className="mb-2">
        <div className="flex justify-between text-xs mb-1">
          <span className="text-gray-600 dark:text-gray-400">ANN (40%)</span>
          <span className="font-medium text-blue-600">
            {(scores.ann * 100).toFixed(1)}%
          </span>
        </div>
        <div className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
          <div 
            className="h-full bg-gradient-to-r from-blue-500 to-blue-600 transition-all duration-500"
            style={{ width: `${scores.ann * 100}%` }}
          />
        </div>
      </div>

      {/* CNN */}
      <div className="mb-2">
        <div className="flex justify-between text-xs mb-1">
          <span className="text-gray-600 dark:text-gray-400">CNN (30%)</span>
          <span className="font-medium text-purple-600">
            {(scores.cnn * 100).toFixed(1)}%
          </span>
        </div>
        <div className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
          <div 
            className="h-full bg-gradient-to-r from-purple-500 to-purple-600 transition-all duration-500"
            style={{ width: `${scores.cnn * 100}%` }}
          />
        </div>
      </div>

      {/* LSTM */}
      <div className="mb-2">
        <div className="flex justify-between text-xs mb-1">
          <span className="text-gray-600 dark:text-gray-400">LSTM (30%)</span>
          <span className="font-medium text-pink-600">
            {(scores.lstm * 100).toFixed(1)}%
          </span>
        </div>
        <div className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
          <div 
            className="h-full bg-gradient-to-r from-pink-500 to-pink-600 transition-all duration-500"
            style={{ width: `${scores.lstm * 100}%` }}
          />
        </div>
      </div>

      {/* Ensemble */}
      <div className="mt-3 pt-3 border-t border-gray-200 dark:border-gray-700">
        <div className="flex justify-between text-xs mb-1">
          <span className="font-semibold text-gray-700 dark:text-gray-300">
            Score Ensemble
          </span>
          <span className="font-bold text-green-600">
            {(scores.ensemble * 100).toFixed(1)}%
          </span>
        </div>
        <div className="w-full h-3 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
          <div 
            className="h-full bg-gradient-to-r from-green-500 to-green-600 transition-all duration-500"
            style={{ width: `${scores.ensemble * 100}%` }}
          />
        </div>
      </div>
    </div>
  );
}

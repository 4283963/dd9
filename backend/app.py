import sys
from flask import Flask, request, jsonify
from flask_cors import CORS
from packing_algorithm import calculate_packing

app = Flask(__name__)
CORS(app)


@app.route('/api/pack', methods=['POST'])
def pack_parts():
    try:
        data = request.get_json()

        if not data:
            return jsonify({'error': '请求数据为空'}), 400

        sheet_width = float(data.get('sheet_width', 0))
        sheet_height = float(data.get('sheet_height', 0))
        parts = data.get('parts', [])

        if sheet_width <= 0 or sheet_height <= 0:
            return jsonify({'error': '牛皮尺寸必须大于0'}), 400

        if not parts:
            return jsonify({'error': '请至少添加一个零件'}), 400

        for part in parts:
            if part.get('width', 0) <= 0 or part.get('height', 0) <= 0:
                return jsonify({'error': f"零件 {part.get('name', '')} 的尺寸必须大于0"}), 400
            if part.get('quantity', 1) <= 0:
                return jsonify({'error': f"零件 {part.get('name', '')} 的数量必须大于0"}), 400

        dead_zones = data.get('dead_zones', [])

        for dz in dead_zones:
            if dz.get('x', 0) < 0 or dz.get('y', 0) < 0:
                return jsonify({'error': '死区位置不能为负数'}), 400
            if dz.get('width', 0) <= 0 or dz.get('height', 0) <= 0:
                return jsonify({'error': '死区尺寸必须大于0'}), 400

        result = calculate_packing(sheet_width, sheet_height, parts, dead_zones)

        return jsonify(result)

    except RecursionError:
        sys.setrecursionlimit(sys.getrecursionlimit() * 2)
        return jsonify({'error': '计算深度超限，请减少零件数量后重试'}), 500
    except MemoryError:
        return jsonify({'error': '内存不足，请减少零件数量后重试'}), 500
    except Exception as e:
        return jsonify({'error': f'计算出错：{str(e)}'}), 500


@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001, use_reloader=False)

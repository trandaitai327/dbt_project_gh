{% macro normalize_columns(relation) %}
    {% set columns = adapter.get_columns_in_relation(relation) %}
    {% set normalized_columns = [] %}

    {% for col in columns %}
        {% set name = col.name | default('') %}

        {# 1. Xóa xuống dòng/tab/carriage return #}
        {% set name = name | replace('\n',' ') | replace('\r','') | replace('\t',' ') %}

        {# 2. Xóa khoảng trắng đầu/cuối, nhiều space -> 1 dấu '_' #}
        {% set name = name.strip() %}
        {% set name = name.split() | join('_') %}

        {# 3. Chuyển chữ thường #}
        {% set name = name | lower %}

        {# 4. Bỏ dấu tiếng Việt #}
        {% set name = remove_vietnamese_accents(name) %}

        {# 5. Append nếu không rỗng #}
        {% if name != '' %}
            {% do normalized_columns.append(name) %}
        {% endif %}
    {% endfor %}

    {% do return(normalized_columns) %}
{% endmacro %}
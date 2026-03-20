{{ config(materialized='table', alias='SPACE_CRAFTS') }}

SELECT
    craft,                          
    count(name) as total_people,    
    max(_inserted_at) as updated_at 
FROM PARSED_TABLE           
GROUP BY craft
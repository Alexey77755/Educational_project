
 docker build -t booking_image .
 
git config user.name "Alexey77755"
git config user.email "alex_tnk_bp@mail.ru"

git remote add gitlab git@gitlab.com:my-group5223650/booking.git

docker network create myNetwork

для Windows перенос на новую строке ` вместо \ для linux

docker rm -f booking_db && docker run --name booking_db `
    -p 127.0.0.1:7777:5432 `
    -e POSTGRES_USER=alex `
    -e POSTGRES_PASSWORD=Wddfd23Eyg2ipk46 `
    -e POSTGRES_DB=booking `
    --network=myNetwork `
    --volume pg-booking-data:/var/lib/postgresql/data `
    -d postgres:17.7
    
docker run --name booking_cache `
    -p 7379:6379 `
    --network=myNetwork `
    -d redis:8

docker rm -f booking_cache && 

docker run -d --name booking_cache
    --network=myNetwork 
    --restart unless-stopped -p 127.0.0.1:7379:6379 
    redis:8


docker run --rm --name booking_back `
    -p 9999:8000 `
    --network=myNetwork `
    booking_image `
    

docker run --name booking_celery_worker `
    --network=myNetwork `
    booking_image `
    celery --app=src.tasks.celery_app:celery_instance worker -l INFO

docker run --name booking_celery_beat `
    --network=myNetwork `
    booking_image `
    celery --app=src.tasks.celery_app:celery_instance worker -l INFO -B

docker run --name booking_nginx `
    -v ./nginx.conf:/etc/nginx/nginx.conf `
    --network=myNetwork `
    --rm -p 80:80 nginx

docker run --name booking_nginx `
    -v ./nginx.conf:/etc/nginx/nginx.conf `
    -v /etc/letsencrypt:/etc/letsencrypt `
    -v /var/lib/letsencrypt:/var/lib/letsencrypt `
    --network=myNetwork `
    -d -p 443:443 nginx


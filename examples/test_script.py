from globy_seo_optimizer.processors import (
    font_display,
    purge_css,
    fix_render_blocking,
    optimize_js,
    image_delivery,
    lcp_request_delivery,
)

if __name__ == "__main__":
    folder = r"F:\wifflebats-site-prod"

    font_display.run(folder)        
    purge_css.run(folder)           
    fix_render_blocking.run(folder)   
    optimize_js.run(folder)         
    image_delivery.run(folder)      
    lcp_request_delivery.run(folder) 

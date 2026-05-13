<?php

namespace App\Core\Exceptions;

use Exception;

class InsufficientCreditsException extends Exception
{
    protected $message = 'Insufficient credits';
    protected $code = 402;
}